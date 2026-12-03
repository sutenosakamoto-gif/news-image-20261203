# Day file for the 3 December 2026 world-news broadsheet, skeleton
# v3b + Phase 2 (production master ~/workspace/makefun-skeleton-v3p2/).
# Every story was verified against a dated 3 Dec 2026 wire or
# official source; the full record, the calendar inventory, the
# major-10 sweep and the lead audit live in SOURCES.md.
#
# ART_MODE selects the build: "safe" renders the light version
# (手順A — plain scenes and the split diagram for the vote) and is
# submitted first; "phase2" renders the candidate (手順B — the
# hemicycle and map-split composite leads, the scene-plus-stat
# flood lead) and replaces it only if it checks out and reads no
# worse at 300 px. Items carry both forms: "viz" is the phase-2
# diagram, "viz_safe" the safe one (None = fall back to the scene),
# "art_safe" the safe scene when it differs from "art".
#
# Certainty: CONFIRMED = a wire reports the fact directly;
# OFFICIAL = an official statement or statistic; REPORTED = a wire
# reports it citing a source; CLAIM = one party's claim, with the
# attribution kept inside the headline or deck.
# DATING: substance from 2 Dec (the big Kyiv barrage, the NATO
# ministers' meeting, Brazil's Q3 GDP) and 1 Dec (Buffett's death,
# the start of Papua's riots) is excluded from the page and named
# in DATECHECK instead.

ART_MODE = "safe"

PAPER_NAME = "THE DAY'S WORLD"
DAY_LINE = "THURSDAY 3 DECEMBER 2026"
DEK_LINE = ("India redraws its parliament  \u00b7  Kyiv mall struck  \u00b7  "
            "Gaza\u2019s tents flood in the winter storm")

REGION_TALLY = [("E EUROPE", 5), ("S ASIA", 5), ("SE ASIA", 3),
                ("E ASIA", 6), ("M EAST", 5), ("N AMERICA", 6),
                ("LAT AM", 2), ("OCEANIA", 3), ("W EUROPE", 3),
                ("GLOBAL", 2)]
STORY_TOTAL = 40

# Each featured item: number, region, certainty, headline, deck,
# banner text for the dark band under the picture, source line,
# picture kind, map position as (longitude, latitude). Leads (1-3)
# also carry "why": the WHY IT MATTERS line, kept inside what
# SOURCES.md's lead audit records.
FEATURED = [
    {"no": 1, "region": "E. EUROPE", "level": "CONFIRMED",
     "head": "Russian strike hits a Kyiv shopping mall, killing four",
     "deck": ("Obolon district mall hit on a third day of attacks on "
              "the capital; at least seven wounded, Mayor Klitschko "
              "says."),
     "banner": "OBOLON MALL STRUCK", "src": "Reuters",
     "why": "Day three of strikes on the capital.",
     "chip": "4 KILLED", "art": "city_strike", "geo": (30.5, 50.45),
     "viz": {"kind": "map_split", "box_big": "MALL STRUCK IN OBOLON",
             "box_small": "4 KILLED, 7 WOUNDED \u2014 MAYOR KLITSCHKO"},
     "viz_safe": None},
    {"no": 2, "region": "S. ASIA", "level": "CONFIRMED",
     "head": "India\u2019s parliament clears a bigger, redrawn Lok Sabha",
     "deck": ("Rajya Sabha passes the delimitation package 177\u201365; "
              "seats rise 50% and women\u2019s reservation follows."),
     "banner": "177\u201365 IN THE RAJYA SABHA",
     "src": "The Statesman \u00b7 News18",
     "why": "A bigger House by the 2029 election.",
     "chip": "177\u201365", "art": "chamber_scene", "geo": (77.2, 28.6),
     "viz": {"kind": "hemicycle", "total": 242, "mark": 162,
             "mark_label": "NEEDED FOR 2/3",
             "big": "177", "big_label": "VOTES FOR",
             "parts": [("FOR", 177, (28, 68, 128)),
                       ("AGAINST", 65, (178, 34, 28))]},
     "viz_safe": {"kind": "split", "total": 242, "mark": 162,
                  "mark_text": "162 = TWO-THIRDS OF VOTES CAST",
                  "parts": [("FOR", 177, (28, 68, 128)),
                            ("AGAINST", 65, (178, 34, 28))],
                  "note": "LOK SABHA PASSED IT TUESDAY \u00b7 363\u2013166"}},
    {"no": 3, "region": "MIDDLE EAST", "level": "REPORTED",
     "head": "Winter storm floods Gaza\u2019s tent camps",
     "deck": ("A five-year-old drowned; 4,902 families hit across 67 "
              "sites as some 20,000 tents flood, the winter committee "
              "says."),
     "banner": "GAZA\u2019S TENT CAMPS", "src": "Reuters",
     "why": "Winter reaches camps with no margin.",
     "chip": "20,000 TENTS", "art": "tent_stat", "art_safe": "flood",
     "geo": (34.3, 31.4)},
    {"no": 4, "region": "E. EUROPE", "level": "CONFIRMED",
     "head": "Germany summons Russian envoy",
     "deck": "Protest over the drone that damaged Berlin\u2019s Kyiv embassy.",
     "banner": "ENVOY SUMMONED", "src": "Reuters",
     "chip": "SUMMONS", "art": "parliament", "geo": (13.4, 52.5)},
    {"no": 5, "region": "SE ASIA", "level": "CONFIRMED",
     "head": "Papua riot toll rises to 10",
     "deck": "Six dead in Jayapura, four in Nduga after anniversary unrest.",
     "banner": "ANNIVERSARY UNREST", "src": "Reuters",
     "chip": "10 DEAD", "art": "village", "geo": (140.7, -2.5),
     "viz": {"kind": "kpi_bar", "big": "10", "big_label": "DEAD",
             "bars": [("JAYAPURA", 6, "6"), ("NDUGA", 4, "4")]}},
    {"no": 6, "region": "SE ASIA", "level": "CONFIRMED",
     "head": "Malaysia court clears ex-PM Muhyiddin",
     "deck": "Sedition charge withdrawn after a royal pardon decree.",
     "banner": "SEDITION CHARGE DROPPED", "src": "Reuters",
     "chip": "ACQUITTED", "art": "court_day", "geo": (101.7, 3.1)},
    {"no": 7, "region": "GLOBAL", "level": "CONFIRMED",
     "head": "Gold jumps as Bitcoin slides under $60,000",
     "deck": "Gold +1.8% to $3,692; Brent $95.50; Sensex closes 1.0% lower.",
     "banner": "GOLD UP \u00b7 BITCOIN DOWN", "src": "Hindu BusinessLine",
     "chip": "BTC < $60K", "art": "bullion", "geo": (-74.0, 40.7)},
    {"no": 8, "region": "E. ASIA", "level": "REPORTED",
     "head": "Japan plans \u00a5300bn for rare earths",
     "deck": "\u00a5300bn over five years for seabed metals off Minamitorishima.",
     "banner": "MINAMITORISHIMA", "src": "Kyodo",
     "chip": "\u00a5300BN PLAN", "art": "strait", "geo": (154.0, 24.3),
     "viz": {"kind": "minimap", "shape": "japan",
             "window": (127, 157, 23, 41), "pin": (153.98, 24.28)}},
    {"no": 9, "region": "E. ASIA", "level": "CONFIRMED",
     "head": "Combat patrol over East China Sea",
     "deck": "China\u2019s H-6 bomber and two Y-9s; Japan scrambles jets.",
     "banner": "EAST CHINA SEA PATROL", "src": "Kyodo",
     "chip": "JETS SCRAMBLED", "art": "jets", "geo": (124.0, 27.0)},
    {"no": 10, "region": "E. EUROPE", "level": "OFFICIAL",
     "head": "Serbia\u2019s NIS seeks new US sanctions waiver",
     "deck": "Russian-owned refiner\u2019s current waiver expires on 11 December.",
     "banner": "WAIVER EXPIRES DEC 11", "src": "Reuters",
     "chip": "DEC 11 DEADLINE", "art": "oilfield", "geo": (20.5, 44.8)},
    {"no": 11, "region": "MIDDLE EAST", "level": "OFFICIAL",
     "head": "US clears Syria for military aid",
     "deck": "Trump\u2019s determination published; Damascus welcomes the thaw.",
     "banner": "DAMASCUS WELCOMES IT", "src": "Malay Mail \u00b7 Gulf News",
     "chip": "AID CLEARED", "art": "assembly", "geo": (36.3, 33.5)},
    {"no": 12, "region": "N. AMERICA", "level": "REPORTED",
     "head": "IMF, World Bank chiefs left off G20 list",
     "deck": "Bloomberg: no invite for the Florida summit.",
     "banner": "G20 SNUB REPORTED", "src": "Reuters",
     "chip": "NOT INVITED", "art": "empty_seats", "geo": (-77.0, 38.9)},
    {"no": 13, "region": "E. ASIA", "level": "CONFIRMED",
     "head": "Court upholds ex-first lady\u2019s 5-year term",
     "deck": "Supreme Court confirms the sentence in the jobs-for-gifts case.",
     "banner": "SENTENCE UPHELD", "src": "Japan Times",
     "chip": "5 YEARS UPHELD", "art": "court", "geo": (127.0, 37.6)},
]

# Briefs: number, one headline line, source name as recorded in
# SOURCES.md, and an inline certainty chip where the sourcing calls
# for one. Headlines are compressed for the narrower ALSO columns
# and set in sentence case; wording-only trims, facts unchanged.
BRIEFS = [
    (14, "Mercosur summit in Montevideo", "MercoPress", None),
    (15, "Meta removes under-16s in Australia", "NZ Herald", None),
    (16, "Ressa tells ICC of Duterte-era killings", "Japan Times", None),
    (17, "Seoul revives collaborators-assets panel", "Yonhap", None),
    (18, "Japan starts tapering gasoline subsidy", "Kyodo", None),
    (19, "Japan: counterstrike missiles to Hokkaido", "Kyodo", None),
    (20, "Saudi-Qatar defence deal", "Gulf News", "REPORTED"),
    (21, "Senate vote looms on Saudi nuclear deal", "AFP", None),
    (22, "BBC loses appeal in Trump $10bn case", "Telegraph", None),
    (23, "Verstappen to race at Daytona", "Japan Times", None),
    (24, "Lyon speaks out on Test squad snub", "NZ Herald", None),
    (25, "Fiji, Samoa, Australia in U15 semis", "FIBA", None),
    (26, "26 firms chase critical-mineral blocks", "Livemint", None),
    (27, "NPS equity cap may rise to 75%", "BusinessLine", None),
    (28, "Nine hurt in overnight strike on Kharkiv", "Reuters", None),
    (29, "2 cargo ships hit off Odesa", "Reuters", "CLAIM"),
    (30, "Houthi debris injures 4 in Riyadh", "Gulf News", None),
    (31, "UNRWA fires 70 Gaza staff", "Guardian", None),
    (32, "7 killed at Guatemala club", "N Globe", "REPORTED"),
    (33, "Fire kills 4 near Barcelona", "N Globe", "REPORTED"),
    (34, "Florida copter crash kills 2", "N Globe", "REPORTED"),
    (35, "World passes 2\u00b0C mark", "WireMinute", "REPORTED"),
    (36, "US curbs Pakistan bank", "WireMinute",
     "REPORTED"),
    (37, "Delhi air severe as AQI tops 300", "N Globe", None),
    (38, "Paris region in flu epidemic", "N Globe", "REPORTED"),
    (39, "LA lifts all storm evacuation orders", "N Globe", None),
    (40, "France: 8 more reactors", "RFI", "REPORTED"),
]

# Emblematic figures for the numbers strip: big value, small caption.
FIGURES = [
    ("177\u201365", "RAJYA SABHA VOTE"),
    ("20,000", "GAZA TENTS FLOODED"),
    ("$3,692", "GOLD, +1.8% ON THE DAY"),
    ("10", "DEAD IN PAPUA UNREST"),
    ("92.97", "RUPEE AT A RECORD LOW"),
    ("$59,650", "BITCOIN, DOWN 1.4%"),
]

# The day in time order. Times are UTC; day-part labels are used
# where an exact time was not wire-verified. (Full list, kept for
# the record; the page draws TIMELINE_BAND instead.)
TIMELINE = [
    ("OVERNIGHT", "Russian strike injures nine in Kharkiv"),
    ("06:36", "Kuala Lumpur court acquits Muhyiddin"),
    ("MORNING", "Russian strike hits a Kyiv shopping mall"),
    ("08:49", "Gaza winter committee publishes its flood toll"),
    ("08:50", "Serbia\u2019s NIS requests a US waiver extension"),
    ("09:42", "Rajya Sabha passes the delimitation package"),
    ("09:52", "Sensex closes 1.0% lower in Mumbai"),
    ("DAY", "Germany summons Russia\u2019s ambassador"),
]

# The six main beats for the one-line UTC timeline band.
TIMELINE_BAND = [
    ("06:36", "Muhyiddin acquitted"),
    ("08:49", "Gaza flood toll"),
    ("08:50", "NIS seeks waiver"),
    ("09:42", "Delhi votes pass"),
    ("09:52", "Sensex ends -1.0%"),
    ("THU", "Kyiv mall struck"),
]

# Dated exclusions: day label, then what happened and why it is not
# presented as 3 Dec news. (Full audit list, kept for the record and
# for the QA keyword guard; the page draws DATECHECK_COMPACT.)
DATECHECK = [
    ("TUE 1 DEC",
     "Warren Buffett dies at 96 (Berkshire Hathaway announcement); "
     "Papua\u2019s independence-anniversary riots begin (Thursday\u2019s toll "
     "update is #5)."),
    ("WED 2 DEC",
     "The big Kyiv barrage: at least 21 killed across Ukraine, the "
     "German embassy and the National Opera damaged (Thursday\u2019s "
     "stories are #1 and #4); a Kharkiv bus-station strike kills six; "
     "the UAE withdraws from the Sudan Quad."),
    ("WED 2 DEC",
     "NATO foreign ministers meet in Brussels with no consensus; "
     "Israel demolishes six settler outposts and discloses the first "
     "Arrow-4 flight test; Pope Leo XIV condemns the church attacks."),
    ("WED 2 DEC",
     "Iran logs two more Hormuz tanker mine strikes and the LNG "
     "tanker MT Glasgow is confirmed hit; Nigeria passes its "
     "\u20a666.46tn budget; CAF Awards in Lagos (Hakimi, Chawinga)."),
    ("WED 2 DEC",
     "Brazil\u2019s Q3 GDP contracts 0.4%; the US threatens FAO funding; "
     "Estonia closes its road border crossings with Russia; France\u2019s "
     "PM weighs forcing the 2027 budget through."),
    ("MON 30 NOV",
     "Duterte\u2019s ICC trial opens in The Hague; Kim Jong Un\u2019s China "
     "visit is announced."),
    ("NOT YET",
     "Fri 4 Dec: the US payrolls report and the RBI rate decision."),
    ("UNVERIFIED",
     "A Mauritania boat-disaster toll, an Alaska M7.4 earthquake "
     "claim and a France poverty-record figure carried only by a "
     "social-media graphic \u2014 not used."),
]

# The same exclusions compressed into one flowing text for the
# compact DATE CHECK band (badge at left, 2-3 lines).
DATECHECK_COMPACT = (
    "Wed 2 Dec: Kyiv\u2019s heaviest barrage \u2014 21+ killed, German embassy "
    "and National Opera hit (Thursday\u2019s mall strike is #1); Kharkiv "
    "bus station, six dead; UAE quits the Sudan Quad; NATO meets, no "
    "consensus; Arrow-4 test; Brazil GDP -0.4%; Estonia closes Russia "
    "border posts. Tue 1 Dec: Warren Buffett dies at 96; Papua\u2019s riots "
    "begin (Thursday toll is #5). Mon 30 Nov: Duterte\u2019s ICC trial "
    "opens. Fri 4 Dec (not yet): US payrolls, RBI decision. "
    "Unverified: Mauritania boat toll, Alaska quake \u2014 not used.")

LEGEND = ("CONFIRMED = 2+ outlets  \u00b7  OFFICIAL = on the record  \u00b7  "
          "REPORTED = one outlet  \u00b7  CLAIM = one side\u2019s account")
# Legend bar groups in draw order: (level, definition).
LEGEND_GROUPS = [("CONFIRMED", "2+ outlets"),
                 ("OFFICIAL", "on the record"),
                 ("REPORTED", "one outlet"),
                 ("CLAIM", "one side\u2019s account")]
FOOTNOTE = "Scenes are drawn illustrations, not photographs."
