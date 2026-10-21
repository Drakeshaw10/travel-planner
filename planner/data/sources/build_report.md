# Destination build report

Built 2026-10-21 by `scripts/build_destinations.py`. Generated file: do not edit.
Check the evidence behind each row; fix a wrong value with an override (`overrides.csv`, with a reason), not by editing `destinations.csv`.

Place counts are within each group's radius (see `PLACE_GROUPS`), from Geoapify Places; map data (c) OpenStreetMap contributors (ODbL).

## North Goa (`north-goa`)

- Wikipedia: North_Goa_district; 16,365 page views in 12 months -> crowd level 5
- Elevation 22 m; yearly rain 3,127 mm; best months [1, 2, 3, 4, 5, 11, 12]
- Nearby places: beach 35, forest 1, parks 7, peaks 5, heritage 35, worship 100, food 500, nightlife 50, spa 0
- Airport GOI (Goa Dabolim International Airport), about 17 km by road; station KRMI (KARMALI, 14 trains)
- Result: settings ['beach', 'forest', 'heritage', 'city']; moods ['romantic', 'social']; interests ['food', 'temples', 'history', 'nightlife', 'wildlife', 'trekking', 'water sports', 'photography']; avoid ['crowds', 'rain']
- Overrides: crowd_level = 5 (Page views are for the district article (16k a year), not Goa itself; North Goa's beaches are among India's busiest)
- Changed from previous CSV: moods: adventurous|romantic|social|spiritual -> romantic|social

## South Goa (`south-goa`)

- Wikipedia: South_Goa_district; 23,687 page views in 12 months -> crowd level 4
- Elevation 20 m; yearly rain 3,312 mm; best months [1, 2, 3, 4, 5, 11, 12]
- Nearby places: beach 16, forest 0, parks 0, peaks 3, heritage 12, worship 100, food 414, nightlife 50, spa 0
- Airport GOI (Goa Dabolim International Airport), about 23 km by road; station MAO (MADGAON, 60 trains)
- Result: settings ['beach', 'heritage', 'city']; moods ['romantic', 'social']; interests ['food', 'temples', 'history', 'nightlife', 'trekking', 'water sports', 'photography']; avoid ['crowds', 'rain']
- Overrides: crowd_level = 4 (Page views are for the district article (24k a year), not Goa itself; quieter than North Goa but still busy)
- Changed from previous CSV: settings: beach|city -> beach|heritage|city; moods: adventurous|romantic|social|spiritual -> romantic|social; interests: food|temples|nightlife|trekking|water sports|photography -> food|temples|history|nightlife|trekking|water sports|photography

## Gokarna (`gokarna`)

- Wikipedia: Gokarna,_Karnataka; 78,921 page views in 12 months -> crowd level 2
- Elevation 2 m; yearly rain 3,248 mm; best months [1, 2, 3, 4, 11, 12]
- Nearby places: beach 21, forest 1, parks 0, peaks 1, heritage 1, worship 41, food 85, nightlife 1, spa 0
- Airport GOI (Goa Dabolim International Airport), about 138 km by road; station KT (KUMTA, 18 trains)
- Result: settings ['beach']; moods ['calm', 'romantic', 'spiritual']; interests ['food', 'temples', 'water sports', 'photography']; avoid ['long drives', 'rain']
- Spiritual: Wikipedia says "temple town"
- Changed from previous CSV: moods: calm|adventurous|romantic|spiritual -> calm|romantic|spiritual

## Varkala (`varkala`)

- Wikipedia: Varkala; 46,694 page views in 12 months -> crowd level 1
- Elevation 0 m; yearly rain 2,696 mm; best months [1, 2, 3, 12]
- Nearby places: beach 8, forest 1, parks 0, peaks 0, heritage 5, worship 100, food 125, nightlife 7, spa 1
- Airport TRV (Thiruvananthapuram International Airport), about 49 km by road; station VAK (VARKALA, 48 trains)
- Result: settings ['beach']; moods ['calm', 'romantic']; interests ['food', 'temples', 'water sports', 'photography']; avoid []
- Overrides: settings- = heritage (Of its 5 named historic places, 2 are mislabelled (a childcare centre and a shop); a beach town, not a heritage trip)
- Changed from previous CSV: settings: beach|city -> beach; moods: calm|adventurous|romantic|social|spiritual -> calm|romantic

## Alappuzha backwaters (`alappuzha`)

- Wikipedia: Alappuzha; 86,146 page views in 12 months -> crowd level 2
- Elevation 10 m; yearly rain 2,742 mm; best months [1, 2, 3, 12]
- Nearby places: beach 9, forest 3, parks 3, peaks 0, heritage 2, worship 100, food 100, nightlife 7, spa 0
- Airport COK (Cochin International Airport), about 96 km by road; station ALLP (ALLEPPEY, 56 trains)
- Result: settings ['beach', 'forest', 'backwaters']; moods ['calm', 'romantic']; interests ['food', 'temples', 'wildlife', 'water sports', 'photography']; avoid []
- Overrides: settings+ = backwaters (Hub of the Kerala backwaters; maps have no category for backwaters)
- Changed from previous CSV: settings: beach|forest|city|backwaters -> beach|forest|backwaters; moods: calm|adventurous|romantic|social|spiritual -> calm|romantic

## Kumarakom (`kumarakom`)

- Wikipedia: Kumarakom; 19,771 page views in 12 months -> crowd level 1
- Elevation 10 m; yearly rain 3,563 mm; best months [1, 2, 3, 12]
- Nearby places: beach 5, forest 3, parks 4, peaks 0, heritage 8, worship 100, food 82, nightlife 9, spa 0
- Airport COK (Cochin International Airport), about 80 km by road; station KTYM (KOTTAYAM, 84 trains)
- Result: settings ['forest', 'backwaters']; moods ['calm', 'romantic']; interests ['food', 'temples', 'wildlife', 'photography']; avoid []
- Overrides: settings+ = backwaters (On Vembanad Lake in the Kerala backwaters; maps have no category for backwaters); settings- = beach (On Vembanad Lake: the map's beaches are lakeside spots and there is no sea beach); settings- = heritage (The named historic buildings are working mosques, temples and old family homes, not sights)
- Changed from previous CSV: moods: calm|adventurous|romantic|social|spiritual -> calm|romantic; interests: food|temples|nightlife|wildlife|photography -> food|temples|wildlife|photography

## Munnar (`munnar`)

- Wikipedia: Munnar; 103,064 page views in 12 months -> crowd level 3
- Elevation 1452 m; yearly rain 4,120 mm; best months [1, 2, 3, 12]
- Nearby places: beach 0, forest 5, parks 3, peaks 24, heritage 0, worship 39, food 35, nightlife 0, spa 0
- Airport COK (Cochin International Airport), about 94 km by road; station none within reach
- Result: settings ['hills', 'forest']; moods ['calm', 'adventurous', 'romantic']; interests ['food', 'temples', 'wildlife', 'trekking', 'photography']; avoid ['rain']

## Wayanad (`wayanad`)

- Wikipedia: Wayanad_district; 87,383 page views in 12 months -> crowd level 2
- Elevation 775 m; yearly rain 2,393 mm; best months [1, 2, 3, 4, 11, 12]
- Nearby places: beach 0, forest 3, parks 2, peaks 9, heritage 2, worship 86, food 39, nightlife 2, spa 0
- Airport CCJ (Calicut International Airport), about 73 km by road; station NIL (Nilambur Road, 14 trains)
- Result: settings ['hills', 'forest']; moods ['calm', 'romantic']; interests ['food', 'temples', 'wildlife', 'trekking', 'photography']; avoid []
- Changed from previous CSV: moods: calm|adventurous|romantic -> calm|romantic

## Coorg (Madikeri) (`coorg`)

- Wikipedia: Madikeri; 41,389 page views in 12 months -> crowd level 3
- Elevation 1151 m; yearly rain 2,544 mm; best months [1, 2, 3, 4, 11, 12]
- Nearby places: beach 0, forest 0, parks 0, peaks 4, heritage 1, worship 10, food 21, nightlife 4, spa 0
- Airport CNN (Kannur International Airport), about 78 km by road; station none within reach
- Result: settings ['hills']; moods ['calm', 'romantic']; interests ['trekking', 'photography']; avoid ['rain']
- Overrides: crowd_level = 3 (Page views are for the Madikeri town article; Coorg is a popular weekend trip from Bengaluru and Mysuru)
- Changed from previous CSV: moods: calm|adventurous|romantic -> calm|romantic

## Ooty (`ooty`)

- Wikipedia: Ooty; 195,261 page views in 12 months -> crowd level 4
- Elevation 2231 m; yearly rain 2,025 mm; best months [1, 2, 3, 4, 12]
- Nearby places: beach 0, forest 11, parks 0, peaks 4, heritage 1, worship 49, food 32, nightlife 3, spa 0
- Airport CJB (Coimbatore International Airport), about 73 km by road; station MTP (Mettupalayam, 12 trains)
- Result: settings ['hills', 'forest']; moods ['romantic']; interests ['food', 'temples', 'trekking', 'photography']; avoid ['crowds']
- Changed from previous CSV: moods: calm|adventurous|romantic -> romantic

## Kodaikanal (`kodaikanal`)

- Wikipedia: Kodaikanal; 111,029 page views in 12 months -> crowd level 3
- Elevation 2096 m; yearly rain 2,434 mm; best months [1, 2, 3, 4]
- Nearby places: beach 0, forest 2, parks 1, peaks 22, heritage 0, worship 49, food 46, nightlife 0, spa 0
- Airport IXM (Madurai Airport), about 104 km by road; station KQN (KODAIKANAL ROAD, 34 trains)
- Result: settings ['hills']; moods ['calm', 'adventurous', 'romantic']; interests ['food', 'temples', 'wildlife', 'trekking', 'photography']; avoid []
- Changed from previous CSV: settings: hills|heritage -> hills; interests: food|temples|history|wildlife|trekking|photography -> food|temples|wildlife|trekking|photography

## Hampi (`hampi`)

- Wikipedia: Hampi; 143,078 page views in 12 months -> crowd level 4
- Elevation 426 m; yearly rain 763 mm; best months [1, 2, 6, 8, 9, 10, 11, 12]
- Nearby places: beach 0, forest 2, parks 0, peaks 7, heritage 90, worship 100, food 59, nightlife 1, spa 0
- Airport HBX (Hubballi Airport), about 192 km by road; station HPT (HOSPET JN, 30 trains)
- Result: settings ['heritage']; moods ['spiritual']; interests ['food', 'temples', 'history', 'trekking', 'photography']; avoid ['crowds', 'long drives', 'heat']
- Spiritual: Wikipedia says "monastery"
- Changed from previous CSV: moods: adventurous|spiritual -> spiritual

## Mysuru (`mysuru`)

- Wikipedia: Mysore; 199,570 page views in 12 months -> crowd level 5
- Elevation 747 m; yearly rain 1,205 mm; best months [1, 2, 6, 9, 11, 12]
- Nearby places: beach 0, forest 1, parks 1, peaks 2, heritage 4, worship 100, food 158, nightlife 18, spa 0
- Airport MYQ (Mysore Airport), about 11 km by road; station MYS (MYSORE JN, 69 trains)
- Result: settings ['heritage', 'city']; moods ['social']; interests ['food', 'temples', 'history', 'nightlife', 'wildlife', 'photography']; avoid ['crowds']
- Changed from previous CSV: settings: city -> heritage|city; moods: adventurous|social|spiritual -> social; interests: food|temples|nightlife|wildlife -> food|temples|history|nightlife|wildlife|photography

## Puducherry (`puducherry`)

- Wikipedia: Pondicherry; 383,131 page views in 12 months -> crowd level 5
- Elevation 10 m; yearly rain 1,440 mm; best months [1, 2, 3, 4, 7, 8, 9]
- Nearby places: beach 19, forest 7, parks 2, peaks 0, heritage 2, worship 100, food 304, nightlife 16, spa 0
- Airport PNY (Pondicherry Airport), about 5 km by road; station PDY (Puducherry, 18 trains)
- Result: settings ['beach', 'forest', 'city']; moods ['romantic', 'social']; interests ['food', 'temples', 'nightlife', 'wildlife', 'water sports', 'photography']; avoid ['crowds']
- Changed from previous CSV: moods: adventurous|romantic|social|spiritual -> romantic|social

## Mahabalipuram (`mahabalipuram`)

- Wikipedia: Mamallapuram; 91,490 page views in 12 months -> crowd level 2
- Elevation 11 m; yearly rain 1,576 mm; best months [1, 2, 3, 4, 7, 8, 9]
- Nearby places: beach 1, forest 8, parks 0, peaks 1, heritage 27, worship 25, food 51, nightlife 1, spa 0
- Airport MAA (Chennai International Airport), about 54 km by road; station CGL (CHENGALPATTU, 94 trains)
- Result: settings ['heritage']; moods ['calm']; interests ['food', 'temples', 'history', 'photography']; avoid []

## Havelock Island (Andamans) (`havelock`)

- Wikipedia: Havelock_Island; 30,591 page views in 12 months -> crowd level 1
- Elevation 2 m; yearly rain 2,288 mm; best months [1, 2, 3, 4, 12]
- Nearby places: beach 11, forest 0, parks 0, peaks 0, heritage 0, worship 7, food 40, nightlife 3, spa 0
- Airport IXZ (Veer Savarkar International Airport / INS Utkrosh), about 60 km by road; station none within reach
- Result: settings ['beach']; moods ['calm', 'romantic', 'adventurous']; interests ['food', 'water sports', 'photography']; avoid []
- Overrides: road_access = false (Island: no road from the mainland; reached by ferry from Port Blair); moods+ = adventurous (Scuba diving and snorkelling are a main reason to visit; Wikipedia's opening paragraph doesn't say so)
- Changed from previous CSV: moods: calm|adventurous|romantic -> calm|romantic|adventurous

## Manali (`manali`)

- Wikipedia: Manali,_Himachal_Pradesh; 155,168 page views in 12 months -> crowd level 4
- Elevation 1879 m; yearly rain 2,524 mm; best months [5, 6, 9, 10]
- Nearby places: beach 0, forest 3, parks 4, peaks 27, heritage 1, worship 69, food 100, nightlife 2, spa 3
- Airport KUU (Kullu Manali Airport), about 53 km by road; station BJPL (BAIJNATH PAPROLA, 12 trains)
- Result: settings ['hills', 'forest']; moods ['adventurous', 'romantic']; interests ['food', 'temples', 'wildlife', 'trekking', 'photography', 'wellness']; avoid ['crowds', 'cold']
- Changed from previous CSV: moods: calm|adventurous|romantic -> adventurous|romantic

## Kasol (`kasol`)

- Wikipedia: Kasol; 127,848 page views in 12 months -> crowd level 3
- Elevation 1546 m; yearly rain 1,840 mm; best months [3, 5, 6, 10, 11, 12]
- Nearby places: beach 0, forest 0, parks 2, peaks 24, heritage 0, worship 4, food 14, nightlife 0, spa 1
- Airport KUU (Kullu Manali Airport), about 28 km by road; station none within reach
- Result: settings ['hills', 'forest']; moods ['calm', 'adventurous', 'romantic']; interests ['wildlife', 'trekking', 'photography']; avoid ['cold']
- Overrides: lat = 32.010 (Wikipedia's Kasol article has no coordinates; village centre on the Parvati river (OpenStreetMap)); lon = 77.315 (Wikipedia's Kasol article has no coordinates; village centre on the Parvati river (OpenStreetMap))
- Changed from previous CSV: best_months: 3|5|6|10|11 -> 3|5|6|10|11|12

## McLeod Ganj (`mcleodganj`)

- Wikipedia: McLeod_Ganj; 135,747 page views in 12 months -> crowd level 4
- Elevation 1734 m; yearly rain 1,694 mm; best months [3, 4, 5, 6, 10, 11]
- Nearby places: beach 0, forest 0, parks 0, peaks 13, heritage 2, worship 100, food 151, nightlife 4, spa 5
- Airport DHM (Kangra Airport), about 13 km by road; station NGRT (NAGROTA, 12 trains)
- Result: settings ['hills']; moods ['adventurous', 'romantic', 'spiritual']; interests ['food', 'temples', 'trekking', 'photography', 'wellness']; avoid ['crowds']
- Overrides: settings- = city (A hill town of cafés: its 151 restaurants within 10 km include Dharamshala's); moods+ = spiritual (Seat of the Dalai Lama and the Tibetan government-in-exile, with Tsuglagkhang temple; Wikipedia's opening paragraph doesn't say so)
- Changed from previous CSV: settings: hills|city -> hills; moods: calm|adventurous|romantic|social|spiritual -> adventurous|romantic|spiritual; best_months: 3|4|5|6|10 -> 3|4|5|6|10|11

## Shimla (`shimla`)

- Wikipedia: Shimla; 212,912 page views in 12 months -> crowd level 5
- Elevation 2121 m; yearly rain 1,225 mm; best months [3, 4, 5, 6, 9, 10, 11]
- Nearby places: beach 0, forest 0, parks 2, peaks 9, heritage 7, worship 11, food 30, nightlife 1, spa 0
- Airport IXC (Shaheed Bhagat Singh International Airport), about 78 km by road; station SML (Shimla, 12 trains)
- Result: settings ['hills', 'forest', 'heritage']; moods ['romantic']; interests ['food', 'history', 'wildlife', 'trekking', 'photography']; avoid ['crowds', 'cold']
- Changed from previous CSV: settings: hills|forest -> hills|forest|heritage; moods: calm|adventurous|romantic -> romantic; interests: food|wildlife|trekking|photography -> food|history|wildlife|trekking|photography; best_months: 3|4|5|6|9|10 -> 3|4|5|6|9|10|11

## Rishikesh (`rishikesh`)

- Wikipedia: Rishikesh; 195,027 page views in 12 months -> crowd level 4
- Elevation 360 m; yearly rain 1,092 mm; best months [1, 2, 3, 4, 9, 10, 11, 12]
- Nearby places: beach 1, forest 0, parks 2, peaks 0, heritage 1, worship 63, food 105, nightlife 1, spa 1
- Airport DED (Dehradun Jolly Grant Airport), about 19 km by road; station RKSH (RISHIKESH, 12 trains)
- Result: settings ['forest']; moods ['spiritual', 'adventurous']; interests ['food', 'temples', 'wildlife', 'photography']; avoid ['crowds']
- Spiritual: Wikipedia says "pilgrimage"
- Overrides: moods+ = adventurous (India's white-water rafting centre on the Ganges, plus bungee jumping; Wikipedia's opening paragraph doesn't say so)
- Changed from previous CSV: moods: calm|adventurous|spiritual -> spiritual|adventurous

## Nainital (`nainital`)

- Wikipedia: Nainital; 124,869 page views in 12 months -> crowd level 3
- Elevation 1971 m; yearly rain 1,783 mm; best months [2, 3, 4, 5, 11, 12]
- Nearby places: beach 0, forest 0, parks 0, peaks 5, heritage 1, worship 9, food 7, nightlife 0, spa 1
- Airport PGH (Pantnagar Airport), about 52 km by road; station KGM (KATHGODAM, 18 trains)
- Result: settings ['hills']; moods ['calm', 'romantic']; interests ['trekking', 'photography']; avoid ['cold']
- Changed from previous CSV: moods: calm|adventurous|romantic -> calm|romantic; best_months: 3|4|5|11 -> 2|3|4|5|11|12

## Jim Corbett (`jim-corbett`)

- Wikipedia: Jim_Corbett_National_Park; 116,480 page views in 12 months -> crowd level 3
- Elevation 502 m; yearly rain 1,158 mm; best months [1, 2, 3, 4, 5, 6, 10, 11, 12]
- Nearby places: beach 0, forest 0, parks 1, peaks 0, heritage 1, worship 1, food 1, nightlife 0, spa 0
- Airport PGH (Pantnagar Airport), about 101 km by road; station RMR (RAMNAGAR, 17 trains)
- Result: settings ['forest']; moods ['calm', 'adventurous']; interests ['wildlife', 'photography']; avoid []
- Overrides: settings+ = forest (The point is inside the national park; OpenStreetMap draws it as one protected area rather than many forests)

## Leh (`leh`)

- Wikipedia: Leh; 182,918 page views in 12 months -> crowd level 4
- Elevation 3414 m; yearly rain 290 mm; best months [5, 6, 7, 8, 9]
- Nearby places: beach 0, forest 9, parks 0, peaks 7, heritage 10, worship 78, food 81, nightlife 1, spa 0
- Airport IXL (Leh Kushok Bakula Rimpochee Airport), about 4 km by road; station none within reach
- Result: settings ['hills', 'desert', 'heritage']; moods ['adventurous', 'romantic', 'spiritual']; interests ['food', 'temples', 'history', 'trekking', 'photography']; avoid ['crowds', 'cold']
- Overrides: moods+ = spiritual (Buddhist monasteries (Thiksey, Hemis, Shey) are a main reason to visit; Wikipedia's opening paragraph doesn't say so)
- Changed from previous CSV: moods: calm|adventurous|romantic -> adventurous|romantic|spiritual; best_months: 6|7|8|9 -> 5|6|7|8|9

## Jaipur (`jaipur`)

- Wikipedia: Jaipur; 381,087 page views in 12 months -> crowd level 5
- Elevation 439 m; yearly rain 640 mm; best months [1, 2, 3, 9, 10, 11, 12]
- Nearby places: beach 0, forest 4, parks 1, peaks 0, heritage 22, worship 100, food 185, nightlife 23, spa 0
- Airport JAI (Jaipur International Airport), about 13 km by road; station JP (JAIPUR, 161 trains)
- Result: settings ['heritage', 'city']; moods ['social']; interests ['food', 'temples', 'history', 'nightlife', 'wildlife', 'photography']; avoid ['crowds', 'heat']
- Changed from previous CSV: moods: adventurous|social|spiritual -> social

## Udaipur (`udaipur`)

- Wikipedia: Udaipur; 185,752 page views in 12 months -> crowd level 4
- Elevation 603 m; yearly rain 855 mm; best months [1, 2, 3, 6, 10, 11, 12]
- Nearby places: beach 0, forest 2, parks 1, peaks 0, heritage 12, worship 53, food 152, nightlife 4, spa 0
- Airport UDR (Maharana Pratap Airport), about 29 km by road; station UDZ (UDAIPUR CITY, 24 trains)
- Result: settings ['heritage', 'city']; moods ['social', 'romantic']; interests ['food', 'temples', 'history', 'wildlife', 'photography']; avoid ['crowds']
- Overrides: moods+ = romantic (The "City of Lakes": lake palaces and boat rides make it a classic couples trip, which the setting rules can't see)
- Changed from previous CSV: settings: heritage -> heritage|city; moods: adventurous -> social|romantic

## Jaisalmer (`jaisalmer`)

- Wikipedia: Jaisalmer; 112,189 page views in 12 months -> crowd level 3
- Elevation 253 m; yearly rain 324 mm; best months [1, 2, 3, 11, 12]
- Nearby places: beach 0, forest 0, parks 0, peaks 0, heritage 12, worship 11, food 78, nightlife 1, spa 0
- Airport JSA (Jaisalmer Airport), about 7 km by road; station JSM (JAISALMER, 10 trains)
- Result: settings ['desert', 'heritage']; moods ['calm', 'adventurous', 'romantic']; interests ['food', 'history', 'photography']; avoid ['heat']
- Changed from previous CSV: settings: desert -> desert|heritage; interests: food|photography -> food|history|photography

## Ranthambore (`ranthambore`)

- Wikipedia: Ranthambore_National_Park; 64,141 page views in 12 months -> crowd level 2
- Elevation 294 m; yearly rain 890 mm; best months [1, 2, 3, 9, 10, 11, 12]
- Nearby places: beach 0, forest 0, parks 3, peaks 1, heritage 2, worship 12, food 2, nightlife 1, spa 0
- Airport JAI (Jaipur International Airport), about 147 km by road; station SWM (SAWAI MADHOPUR, 97 trains)
- Result: settings ['forest']; moods ['calm', 'adventurous']; interests ['wildlife', 'photography']; avoid ['long drives', 'heat']

## Rann of Kutch (`rann-of-kutch`)

- Wikipedia: Rann_of_Kutch; 49,573 page views in 12 months -> crowd level 1
- Elevation 5 m; yearly rain 510 mm; best months [1, 2, 9, 11, 12]
- Nearby places: beach 0, forest 0, parks 0, peaks 0, heritage 0, worship 0, food 0, nightlife 0, spa 0
- Airport BHJ (Bhuj Airport), about 71 km by road; station BHUJ (BHUJ, 12 trains)
- Result: settings ['desert']; moods ['calm', 'adventurous', 'romantic']; interests ['photography']; avoid ['heat']
- Overrides: lat = 23.758 (Wikipedia's point is mid salt marsh (every map count 0); use Dhordo, the White Rann village where visitors stay (Geoapify geocoder)); lon = 69.511 (Wikipedia's point is mid salt marsh (every map count 0); use Dhordo, the White Rann village where visitors stay (Geoapify geocoder)); settings+ = desert (Salt desert; ERA5 rain for 2020-2024 is above the 400 mm rule, but the Rann is barren salt flat)

## Varanasi (`varanasi`)

- Wikipedia: Varanasi; 542,519 page views in 12 months -> crowd level 5
- Elevation 79 m; yearly rain 1,250 mm; best months [1, 2, 3, 10, 11, 12]
- Nearby places: beach 0, forest 4, parks 0, peaks 0, heritage 3, worship 100, food 175, nightlife 13, spa 0
- Airport VNS (Lal Bahadur Shastri International Airport), about 28 km by road; station BCY (VARANASI CITY, 40 trains)
- Result: settings ['city', 'heritage']; moods ['social', 'spiritual']; interests ['food', 'temples', 'history', 'nightlife', 'photography']; avoid ['crowds', 'heat']
- Spiritual: Wikipedia says "pilgrimage"
- Overrides: station_code = BSB (Varanasi Jn is the main station (211 stopping trains); the rule picks Varanasi City because it is 1 km nearer); settings+ = heritage (One of the world's oldest living cities (ghats, temples, Sarnath nearby); OpenStreetMap names only 3 historic sites within 15 km)
- Changed from previous CSV: settings: city -> city|heritage; interests: food|temples|nightlife -> food|temples|history|nightlife|photography

## Agra (`agra`)

- Wikipedia: Agra; 320,171 page views in 12 months -> crowd level 5
- Elevation 183 m; yearly rain 841 mm; best months [1, 2, 3, 10, 11, 12]
- Nearby places: beach 0, forest 3, parks 1, peaks 0, heritage 10, worship 100, food 163, nightlife 8, spa 1
- Airport AGR (Agra Airport / Agra Air Force Station), about 8 km by road; station AF (AGRA FORT, 61 trains)
- Result: settings ['heritage', 'city']; moods ['social']; interests ['food', 'temples', 'history', 'wildlife', 'photography']; avoid ['crowds', 'heat']
- Changed from previous CSV: moods: adventurous|social|spiritual -> social; interests: food|temples|history|nightlife|wildlife|photography -> food|temples|history|wildlife|photography

## Khajuraho (`khajuraho`)

- Wikipedia: Khajuraho; 33,683 page views in 12 months -> crowd level 1
- Elevation 218 m; yearly rain 1,173 mm; best months [1, 2, 3, 10, 11, 12]
- Nearby places: beach 0, forest 0, parks 1, peaks 0, heritage 14, worship 29, food 24, nightlife 0, spa 0
- Airport HJR (Khajuraho Airport), about 5 km by road; station MBA (MAHOBA, 28 trains)
- Result: settings ['heritage']; moods ['calm']; interests ['temples', 'history', 'wildlife', 'photography']; avoid ['heat']
- Overrides: settings+ = heritage (UNESCO World Heritage temple group; OpenStreetMap tags the temples as places of worship rather than heritage); station_code = KURJ (Khajuraho has its own station with direct trains from Delhi; it has fewer than the rule's 10 trains, so the rule picks Mahoba 51 km away)
- Changed from previous CSV: moods: calm|adventurous -> calm; interests: temples|wildlife|photography|history -> temples|history|wildlife|photography

## Amritsar (`amritsar`)

- Wikipedia: Amritsar; 215,420 page views in 12 months -> crowd level 5
- Elevation 234 m; yearly rain 720 mm; best months [1, 2, 3, 4, 8, 9, 10, 11, 12]
- Nearby places: beach 0, forest 1, parks 0, peaks 0, heritage 4, worship 50, food 60, nightlife 2, spa 3
- Airport ATQ (Sri Guru Ram Das Ji International Airport), about 13 km by road; station ASR (AMRITSAR JN, 89 trains)
- Result: settings ['heritage', 'city']; moods ['social', 'spiritual']; interests ['food', 'temples', 'history', 'photography', 'wellness']; avoid ['crowds', 'heat']
- Overrides: settings+ = city|heritage (A city of over a million (Golden Temple, Jallianwala Bagh, Gobindgarh Fort); OpenStreetMap is sparse here (60 restaurants within 10 km)); moods+ = spiritual (Home of the Golden Temple, Sikhism's holiest site; Wikipedia's opening paragraph doesn't say so)
- Changed from previous CSV: settings: city|heritage -> heritage|city; moods: social -> social|spiritual; interests: food|temples|photography|wellness|history -> food|temples|history|photography|wellness

## Darjeeling (`darjeeling`)

- Wikipedia: Darjeeling; 355,704 page views in 12 months -> crowd level 5
- Elevation 2050 m; yearly rain 2,953 mm; best months [3, 4, 11]
- Nearby places: beach 0, forest 6, parks 3, peaks 1, heritage 0, worship 29, food 49, nightlife 2, spa 0
- Airport IXB (Bagdogra Airport), about 52 km by road; station SGUJ (SILIGURI JN, 32 trains)
- Result: settings ['hills', 'forest']; moods ['romantic']; interests ['food', 'temples', 'wildlife', 'trekking', 'photography']; avoid ['crowds', 'cold', 'rain']
- Overrides: station_code = NJP (New Jalpaiguri is where long-distance trains for Darjeeling stop; the rule picks Siliguri Jn (38 km) with fewer trains)
- Changed from previous CSV: moods: calm|adventurous|romantic -> romantic; best_months: 3|4 -> 3|4|11

## Gangtok (`gangtok`)

- Wikipedia: Gangtok; 119,052 page views in 12 months -> crowd level 3
- Elevation 1588 m; yearly rain 5,099 mm; best months [3, 4, 5, 10, 11, 12]
- Nearby places: beach 0, forest 0, parks 2, peaks 3, heritage 0, worship 42, food 44, nightlife 2, spa 0
- Airport IXB (Bagdogra Airport), about 101 km by road; station NMZ (NEW MAL JN, 20 trains)
- Result: settings ['hills', 'forest']; moods ['calm', 'romantic']; interests ['food', 'temples', 'wildlife', 'trekking', 'photography']; avoid ['rain']
- Overrides: best_months = 3|4|5|10|11|12 (The weather grid cell (~25 km) averages in the wetter slopes: it gives 270-580 mm for Mar-May and Oct, so only Nov-Dec passed; these are Sikkim's usual seasons)
- Changed from previous CSV: moods: calm|adventurous|romantic -> calm|romantic; best_months: 11|12 -> 3|4|5|10|11|12

## Shillong (`shillong`)

- Wikipedia: Shillong; 141,991 page views in 12 months -> crowd level 4
- Elevation 1445 m; yearly rain 1,688 mm; best months [1, 2, 3, 4, 11, 12]
- Nearby places: beach 0, forest 4, parks 0, peaks 4, heritage 0, worship 65, food 35, nightlife 3, spa 0
- Airport SHL (Shillong Airport), about 21 km by road; station none within reach
- Result: settings ['hills']; moods ['romantic']; interests ['food', 'temples', 'trekking', 'photography']; avoid ['crowds']
- Changed from previous CSV: moods: calm|adventurous|romantic -> romantic

## Kaziranga (`kaziranga`)

- Wikipedia: Kaziranga_National_Park; 101,678 page views in 12 months -> crowd level 3
- Elevation 85 m; yearly rain 2,541 mm; best months [1, 2, 3, 11, 12]
- Nearby places: beach 0, forest 0, parks 1, peaks 0, heritage 0, worship 1, food 0, nightlife 0, spa 0
- Airport JRH (Jorhat Airport), about 107 km by road; station none within reach
- Result: settings ['forest']; moods ['calm', 'adventurous']; interests ['wildlife', 'photography']; avoid ['rain']
- Overrides: settings+ = forest (The point is inside the national park; OpenStreetMap draws it as one protected area rather than many forests); airport_iata = JRH (Jorhat is the practical airport; the nearest, Itanagar, is across the Brahmaputra)

## Lonavala (`lonavala`)

- Wikipedia: Lonavala; 94,742 page views in 12 months -> crowd level 2
- Elevation 627 m; yearly rain 2,841 mm; best months [1, 2, 3, 5, 11, 12]
- Nearby places: beach 0, forest 0, parks 0, peaks 18, heritage 21, worship 36, food 20, nightlife 0, spa 0
- Airport NMI (Navi Mumbai International Airport), about 58 km by road; station LNL (LONAVALA, 92 trains)
- Result: settings ['hills', 'heritage']; moods ['calm', 'adventurous', 'romantic']; interests ['temples', 'history', 'trekking', 'photography']; avoid ['rain']

## Mahabaleshwar (`mahabaleshwar`)

- Wikipedia: Mahabaleshwar; 77,255 page views in 12 months -> crowd level 2
- Elevation 1359 m; yearly rain 3,992 mm; best months [1, 2, 3, 4, 5, 11, 12]
- Nearby places: beach 0, forest 2, parks 0, peaks 11, heritage 6, worship 46, food 12, nightlife 0, spa 0
- Airport PNQ (Pune International Airport), about 102 km by road; station KHED (KHED, 13 trains)
- Result: settings ['hills', 'heritage']; moods ['calm', 'adventurous', 'romantic', 'spiritual']; interests ['temples', 'history', 'trekking', 'photography']; avoid ['rain']
- Spiritual: Wikipedia says "pilgrimage"
- Overrides: station_code = STR (Satara is the usual railhead for Mahabaleshwar; the rule picks Khed, on the Konkan side of the ghats)

## Alibaug (`alibaug`)

- Wikipedia: Alibag; 53,591 page views in 12 months -> crowd level 2
- Elevation 2 m; yearly rain 2,412 mm; best months [1, 2, 3, 5, 10, 11, 12]
- Nearby places: beach 6, forest 1, parks 0, peaks 3, heritage 10, worship 12, food 5, nightlife 0, spa 0
- Airport NMI (Navi Mumbai International Airport), about 56 km by road; station ROHA (ROHA, 10 trains)
- Result: settings ['beach', 'heritage']; moods ['calm', 'romantic']; interests ['history', 'trekking', 'water sports', 'photography']; avoid ['rain']
- Changed from previous CSV: moods: calm|adventurous|romantic -> calm|romantic

