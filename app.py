"""Moody Trip Planner: the chat UI.

How a Streamlit app runs: the whole script re-runs top to bottom on every
click or message. So this file keeps no conversation in memory. Every rerun it
asks the graph for the saved state of this trip, draws it, and, if the user
typed something, resumes the graph with that text.
"""

import logging
import uuid

import streamlit as st
from langchain_core.messages import AIMessageChunk, HumanMessage
from langgraph.types import Command

from planner.db import get_checkpointer, load_destinations, load_origins
from planner.graph.build import STREAMING_NODES, build_graph
from planner.graph.nodes.chat import CHANGE_DETAILS, CHANGE_DETAILS_TEXT, PICK, pick_text
from planner.llm_errors import user_message
from planner.llm import get_llm
from ui import shortlist

# Errors are logged in full for the developer (Streamlit Cloud shows these in
# "Manage app" -> logs) and shown to the user as a short, friendly message.
# Raw exception text can leak internals such as hostnames or request ids.
logger = logging.getLogger(__name__)

# Phases in which the trip details are complete and can be changed again.
EDITABLE_PHASES = {"selection", "planning", "done"}

st.set_page_config(page_title="Moody Trip Planner", page_icon="🧭")


@st.cache_resource(show_spinner=False)  # no "Running get_...()" popup for users
def get_graph():
    """Compile the graph once per server process; every session shares it.

    Sharing is safe because the compiled graph holds no per-user data. Each
    trip's state is stored in Postgres under its own thread_id.
    """
    # The reference rows come from Neon (LLD.md "Database schema"), read
    # through planner/db.py's hourly cache.
    return build_graph(get_llm(), get_checkpointer(),
                       destinations=load_destinations, origins=load_origins)


def current_trip_id() -> str:
    """Read the trip id from `?trip=` in the URL, or start a new trip.

    Why the URL and not st.session_state: session state dies when the tab
    closes or the app sleeps. A URL can be bookmarked or shared, and with the
    state in Postgres it reopens the exact conversation.

    The id is user input (anyone can edit a URL), so only a valid UUID is
    accepted. Random UUIDs are also unguessable, which is what keeps one
    person's trip private to whoever has the link.
    """
    try:
        return str(uuid.UUID(st.query_params.get("trip", "")))
    except ValueError:
        trip_id = str(uuid.uuid4())
        st.query_params["trip"] = trip_id
        return trip_id


def stream_reply(graph, payload, config):
    """Run the graph and yield only the text tokens meant for the user.

    stream_mode="messages" yields (token, metadata) for every LLM call in every
    node. metadata["langgraph_node"] says which node made the call, so only
    STREAMING_NODES reach the screen.
    """
    for chunk, metadata in graph.stream(payload, config, stream_mode="messages"):
        if (
            metadata.get("langgraph_node") in STREAMING_NODES
            and isinstance(chunk, AIMessageChunk)
            and isinstance(chunk.content, str)
            and chunk.content
        ):
            yield chunk.content


def run_turn(graph, payload, config):
    """Stream one graph run into an assistant bubble; on failure, offer Retry.

    If a node fails, the exception ends the run but the last checkpoint is
    already saved. The rerun below then finds the trip stopped mid-run and
    shows the Retry button, which resumes from that checkpoint.
    """
    with st.chat_message("assistant"):
        try:
            st.write_stream(stream_reply(graph, payload, config))
        except Exception as exc:
            logger.exception("Graph run failed for %s", config["configurable"]["thread_id"])
            # Say what happened and when Retry can work (e.g. a daily quota
            # that resets in hours), instead of a generic error every time.
            st.session_state.last_error = user_message(exc)
            st.rerun()


st.title("Moody Trip Planner")
st.caption("Not sure where to go? Let's figure it out together.")

trip_id = current_trip_id()
# thread_id tells the checkpointer which trip's state to load and save.
config = {"configurable": {"thread_id": trip_id}}

with st.sidebar:
    if st.button("New trip"):
        st.query_params["trip"] = str(uuid.uuid4())
        st.session_state.pop("last_error", None)
        st.rerun()
    st.caption("Bookmark this page to come back to this trip later.")

try:
    graph = get_graph()
    snapshot = graph.get_state(config)
    if not snapshot.values:
        # A brand-new trip: run greet, which stops at the first interrupt.
        graph.invoke({"messages": []}, config)
        snapshot = graph.get_state(config)
except Exception:
    logger.exception("Could not load trip %s", trip_id)
    st.error("I can't reach the trip database right now. Please refresh in a minute.")
    st.stop()

for msg in snapshot.values.get("messages", []):
    with st.chat_message("user" if isinstance(msg, HumanMessage) else "assistant"):
        st.markdown(msg.content)

# Three possible situations after drawing the history:
# - snapshot.interrupts is set: the graph is paused at wait_for_user and
#   expects the user's next message.
# - snapshot.next is set but there is no interrupt: a run stopped part-way
#   (a node raised). Typing now would have nothing to resume, so offer Retry.
# - neither: nothing to do (cannot happen in Phase 2, the loop never ends).
if snapshot.interrupts:
    # The shortlist cards, while the user is choosing. Drawn from the saved
    # state, so they stay on screen while the user chats about them.
    picked = None
    if snapshot.values.get("phase") == "selection" and snapshot.values.get("candidates"):
        picked = shortlist.render(snapshot.values["candidates"])

    if picked:
        st.session_state.pop("last_error", None)
        with st.chat_message("user"):
            st.markdown(pick_text(picked["name"]))
        # Like "Change trip details": a button resumes the graph with an
        # action instead of text, and wait_for_user records the choice.
        run_turn(graph, Command(resume={"action": PICK, "dest_id": picked["dest_id"]}), config)
        st.rerun()
    # Once the trip details are complete, offer a way back to edit them.
    # Without this, every later message goes to chat and the trip can't change.
    elif snapshot.values.get("phase") in EDITABLE_PHASES and st.button("✏️ Change trip details"):
        st.session_state.pop("last_error", None)
        with st.chat_message("user"):
            st.markdown(CHANGE_DETAILS_TEXT)
        # The click resumes the graph like a typed message, but with an action
        # instead of text; wait_for_user switches back to the constraints phase.
        run_turn(graph, Command(resume=CHANGE_DETAILS), config)
        st.rerun()  # redraw from the saved state, so the button disappears
    elif prompt := st.chat_input("Type your answer..."):
        st.session_state.pop("last_error", None)
        with st.chat_message("user"):
            st.markdown(prompt)
        # Command(resume=...) becomes the return value of interrupt() inside
        # wait_for_user, and the graph carries on from there.
        run_turn(graph, Command(resume=prompt), config)
        # The controls above were chosen from the state loaded at the start of
        # this run. The turn may have changed the phase (e.g. the trip is now
        # complete, so "Change trip details" should appear), so redraw from
        # the saved state.
        st.rerun()
elif snapshot.next:
    st.error(st.session_state.get("last_error", "My last reply didn't finish."))
    if st.button("Retry"):
        st.session_state.pop("last_error", None)
        # Passing None as the input means "continue the pending run from the
        # last checkpoint" rather than starting anything new.
        run_turn(graph, None, config)
        st.rerun()
