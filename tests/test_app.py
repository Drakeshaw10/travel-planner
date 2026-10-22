"""Runs app.py headlessly with a fake model and an in-memory checkpointer.

No API key, network or database is needed. `get_llm`, `get_checkpointer` and
the Neon reference readers are swapped for fakes, which works because app.py
imports them fresh on each run.
"""

import uuid

import pytest
import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver
from streamlit.testing.v1 import AppTest

import planner.db
import planner.llm
import planner.reference
from tests.fakes import FakeChat, FlakyModel

APP = "../app.py"
TIMEOUT = 30  # the first run imports LangChain, which can take longer than AppTest's 3 s default


@pytest.fixture(autouse=True)
def fresh_resources(monkeypatch):
    """Clear Streamlit's cache_resource around every test.

    app.py caches the compiled graph per process. Without clearing it, the
    graph built with one test's fake model would leak into the next test.
    """
    st.cache_resource.clear()
    saver = InMemorySaver()
    monkeypatch.setattr(planner.db, "get_checkpointer", lambda: saver)
    # The reference rows too: without this, a test that reaches the selection
    # phase reads the real Neon tables (found 2026-10-22, when Neon lagged
    # behind a new CSV column). The CSVs hold the same rows.
    monkeypatch.setattr(planner.db, "load_destinations", planner.reference.destinations)
    monkeypatch.setattr(planner.db, "load_origins", planner.reference.origins)
    yield saver
    st.cache_resource.clear()


def use_model(monkeypatch, model):
    monkeypatch.setattr(planner.llm, "get_llm", lambda: model)


def open_app(trip_id=None):
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    if trip_id:
        at.query_params["trip"] = trip_id
    return at.run()


def test_new_trip_gets_id_in_url_and_greeting(monkeypatch):
    use_model(monkeypatch, FakeChat(responses=["unused"]))
    at = open_app()

    assert not at.exception
    uuid.UUID(at.query_params["trip"])  # a valid UUID was put in the URL
    assert at.chat_message[0].markdown[0].value.startswith("Hi!")


def test_chat_round_trip(monkeypatch):
    use_model(monkeypatch, FakeChat(responses=["Waves it is!"]))
    at = open_app()

    at.chat_input[0].set_value("Waves, definitely").run()

    assert not at.exception
    assert at.chat_message[-1].markdown[0].value == "Waves it is!"


def test_reopening_the_link_restores_the_conversation(monkeypatch):
    use_model(monkeypatch, FakeChat(responses=["Waves it is!"]))
    first = open_app()
    trip_id = first.query_params["trip"]
    first.chat_input[0].set_value("Waves, definitely").run()

    # A new AppTest is a new browser session: no st.session_state carried over.
    second = open_app(trip_id)

    texts = [m.markdown[0].value for m in second.chat_message]
    assert texts[1:] == ["Waves, definitely", "Waves it is!"]


def test_invalid_trip_id_starts_a_new_trip(monkeypatch):
    use_model(monkeypatch, FakeChat(responses=["unused"]))
    at = open_app("not-a-uuid")

    assert not at.exception
    assert at.query_params["trip"] != "not-a-uuid"
    uuid.UUID(at.query_params["trip"])


def test_model_error_shows_retry_and_retry_recovers(monkeypatch):
    use_model(monkeypatch, FlakyModel(responses=["Hills it is!"], fail_times=1))
    at = open_app()

    at.chat_input[0].set_value("Hills please").run()

    assert not at.exception
    assert "Something went wrong" in at.error[0].value
    assert len(at.chat_input) == 0  # nothing to type into until the run is retried
    retry = next(b for b in at.button if b.label == "Retry")

    retry.click().run()

    assert not at.exception
    assert not at.error
    assert at.chat_message[-1].markdown[0].value == "Hills it is!"
    assert len(at.chat_input) == 1


def test_new_trip_button_switches_trip(monkeypatch):
    use_model(monkeypatch, FakeChat(responses=["Waves it is!"]))
    at = open_app()
    old_id = at.query_params["trip"]
    at.chat_input[0].set_value("Waves").run()

    next(b for b in at.sidebar.button if b.label == "New trip").click().run()

    assert at.query_params["trip"] != old_id
    assert len(at.chat_message) == 1  # just the greeting


def test_database_down_shows_friendly_error(monkeypatch):
    use_model(monkeypatch, FakeChat(responses=["unused"]))

    def broken():
        raise ConnectionError("could not connect to server")

    monkeypatch.setattr(planner.db, "get_checkpointer", broken)
    at = open_app()

    assert not at.exception
    assert "can't reach the trip database" in at.error[0].value
    assert "could not connect" not in at.error[0].value  # internals not shown


def test_llm_client_settings(monkeypatch):
    secrets = {"LLM_BASE_URL": "https://router.example/v1", "LLM_API_KEY": "test-token", "LLM_MODEL": "test-model"}
    monkeypatch.setattr(planner.llm.st, "secrets", secrets)

    llm = planner.llm.get_llm()

    assert llm.model_name == "test-model"
    assert llm.openai_api_base == "https://router.example/v1"
    assert llm.openai_api_key.get_secret_value() == "test-token"  # read from LLM_API_KEY
    assert llm.request_timeout == 60
    assert llm.max_retries == 2
    assert llm.streaming and llm.stream_usage
    assert planner.llm.get_llm() is llm  # cached per process


def _buttons(at, label):
    return [b for b in at.button if b.label == label]


def test_change_details_button_only_after_trip_is_complete(monkeypatch):
    from datetime import date

    from planner.models import Preferences, TripInputs

    prefs = Preferences(settings=["hills"], moods=["calm"], interests=["food"], pace="slow")
    trip = TripInputs(origin_city="Pune", start_date=date(2030, 11, 20), nights=4,
                      adults=2, budget_inr=60000, modes=["train"])
    use_model(monkeypatch, FakeChat(responses=["ok"], extractions=[prefs, trip, TripInputs()]))
    at = open_app()
    assert not _buttons(at, "✏️ Change trip details")  # discovery: nothing to edit yet

    at.chat_input[0].set_value("calm hills, food, slow").run()
    assert not _buttons(at, "✏️ Change trip details")  # constraints: still collecting
    at.chat_input[0].set_value("Pune, 20 Nov 2030, 4 nights, 2 adults, 60k, train").run()
    assert _buttons(at, "✏️ Change trip details")  # selection: details complete

    _buttons(at, "✏️ Change trip details")[0].click().run()

    assert not at.exception
    texts = [m.markdown[0].value for m in at.chat_message]
    assert "I'd like to change my trip details." in texts
    assert not _buttons(at, "✏️ Change trip details")  # back in constraints
    assert len(at.chat_input) == 1  # the user can type the change


def test_daily_quota_error_shows_the_friendly_message(monkeypatch):
    import httpx
    import openai

    class OutOfQuota(FakeChat):
        def _call(self, *args, **kwargs):
            response = httpx.Response(429, request=httpx.Request("POST", "https://example.test"))
            raise openai.RateLimitError(
                "Error code: 429 - quotaId GenerateRequestsPerDayPerProjectPerModel-FreeTier, "
                "'retryDelay': '3600s'", response=response, body=None)

        _stream = _call

    use_model(monkeypatch, OutOfQuota(responses=["unused"]))
    at = open_app()
    at.chat_input[0].set_value("Hills please").run()

    assert not at.exception
    assert "used up today's free AI allowance" in at.error[0].value
    assert "IST" in at.error[0].value
    assert "googleapis" not in at.error[0].value and "quotaId" not in at.error[0].value
    assert any(b.label == "Retry" for b in at.button)  # it will work after the reset


def test_shortlist_cards_appear_and_pick_works(monkeypatch):
    from datetime import date

    from planner.models import Preferences, TripInputs

    prefs = Preferences(settings=["hills"], moods=["calm"], interests=["trekking"], pace="slow")
    trip = TripInputs(origin_city="Delhi", start_date=date(2030, 11, 20), nights=4,
                      adults=2, budget_inr=40000, modes=["train", "bus"])
    use_model(monkeypatch, FakeChat(responses=["ok"], extractions=[prefs, trip]))
    at = open_app()
    at.chat_input[0].set_value("calm hills, trekking, slow").run()
    assert not [b for b in at.button if b.label.startswith("Pick ")]   # no shortlist yet

    at.chat_input[0].set_value("Delhi, 20 Nov 2030, 4 nights, 2 adults, 40k, train or bus").run()
    picks = [b for b in at.button if b.label.startswith("Pick ")]
    assert not at.exception and 0 < len(picks) <= 5
    assert any("estimate" in c.value for c in at.caption)
    assert len(at.chat_input) == 1   # the user can still ask about the places

    name = picks[0].label.removeprefix("Pick ")
    picks[0].click().run()

    assert not at.exception
    texts = [m.markdown[0].value for m in at.chat_message]
    assert f"Let's go with {name}." in texts
    assert not [b for b in at.button if b.label.startswith("Pick ")]   # cards gone after picking
    assert _buttons(at, "✏️ Change trip details")                      # the trip can still change
