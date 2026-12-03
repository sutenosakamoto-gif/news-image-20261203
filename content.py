# -*- coding: utf-8 -*-
"""Structured content for the one-day news page of Thursday 3 December 2026.

Every fact below was verified for this build against the day's wire
reporting and is recorded, with its sourcing, in SOURCES.md.  This file
holds only data: headlines, decks, figures, the brief tail, the audit
footer and the map pins.  All drawing lives in render.py.
"""

MASTHEAD = "THE WORLD IN ONE DAY"
DAY_LINE = "THURSDAY 3 DECEMBER 2026"
SUBHEAD = ("Russia strikes a Kyiv mall \u00b7 India redraws its parliament "
           "\u00b7 Gaza's tents drown in the storm")
REGION_LINE = ("40 STORIES \u2014 E. EUROPE 5 \u00b7 S. ASIA 5 \u00b7 "
               "SE ASIA 3 \u00b7 E. ASIA 6 \u00b7 MIDDLE EAST 5 \u00b7 "
               "N. AMERICA 6 \u00b7 LATIN AMERICA 2 \u00b7 OCEANIA 3 "
               "\u00b7 W. EUROPE 3 \u00b7 GLOBAL 2")

# The day in numbers: (figure, caption) pairs for the dark strip.
NUMBERS = [
    ("4", "KILLED IN THE KYIV MALL STRIKE"),
    ("177\u201365", "RAJYA SABHA PASSES DELIMITATION"),
    ("20,000", "TENTS FLOODED OR DAMAGED IN GAZA"),
    ("10", "DEAD IN PAPUA UNREST"),
    ("\u00a5300BN", "JAPAN DEEP-SEA RARE-EARTH PLAN"),
    ("92.97", "RUPEE CLOSES AT A RECORD LOW"),
]

# One-row UTC timeline: (time, label) for the day's principal moments.
TIMELINE = [
    ("03:05", "GUATEMALA CITY SHOOTING"),
    ("04:10", "FLORIDA HELICOPTER CRASH"),
    ("06:36", "MUHYIDDIN ACQUITTED"),
    ("07:15", "PARIS ENTERS FLU PHASE"),
    ("08:14", "DELHI AIR TURNS SEVERE"),
    ("08:50", "SERBIA SEEKS NIS WAIVER"),
]

# The three leads.  kind selects the composite art form:
#   map_split   - accurate outline map plus a stat/terms box
#   hemicycle   - dot-seat arch of a vote, big result in the hollow
#   scene_stat  - full scene plus a breakdown stat box
LEADS = [
    {
        "n": 1, "cert": "CONFIRMED", "kind": "map_split",
        "place": "KYIV, UKRAINE",
        "headline": "RUSSIA STRIKES A KYIV SHOPPING MALL",
        "deck": ("A Russian strike hit a shopping centre in the capital "
                 "on the third straight day of attacks, killing four "
                 "people and wounding at least seven, Mayor Klitschko "
                 "said."),
        "why": ("Day three of the strikes on the capital \u2014 and the "
                "embassy damage has pulled Berlin in too (story 4)."),
        "source": "Reuters",
        "stats": [("4", "KILLED"), ("7+", "WOUNDED"),
                  ("DAY 3", "OF STRIKES ON KYIV")],
    },
    {
        "n": 2, "cert": "CONFIRMED", "kind": "hemicycle",
        "place": "NEW DELHI, INDIA",
        "headline": "INDIA PASSES THE GREAT SEAT REDRAW, 177\u201365",
        "deck": ("The Rajya Sabha passed the delimitation package "
                 "177\u201365, clearing the 162 two-thirds line a day "
                 "after the Lok Sabha voted 363\u2013166."),
        "why": ("It sets a 50% bigger Lok Sabha (cap 850) and the 33% "
                "women's quota that follow delimitation, targeted at "
                "2029."),
        "source": "The Statesman \u00b7 Economic Times \u00b7 News18",
        "seats": [("FOR", 177), ("AGAINST", 65)],
        "big": "177\u201365",
        "note": "162 NEEDED TO PASS",
    },
    {
        "n": 3, "cert": "REPORTED", "kind": "scene_stat",
        "place": "GAZA",
        "headline": "WINTER STORM FLOODS 20,000 GAZA TENTS",
        "deck": ("Winter rain swamped the displacement camps: a boy of "
                 "five drowned and some 20,000 tents were flooded or "
                 "damaged, the emergency committee reports."),
        "why": ("4,902 families across 67 sites are affected; Israel "
                "says 103,000+ tents have already been brought in."),
        "source": "Reuters",
        "stats": [("20,000", "TENTS FLOODED OR DAMAGED"),
                  ("4,902", "FAMILIES AFFECTED"),
                  ("67", "DISPLACEMENT SITES")],
        "banner": "THE CAMPS UNDER WATER",
    },
]

# Middle tier, stories 4-13.  art is ("scene", name) or a diagram spec.
FEATURED = [
    {
        "n": 4, "cert": "CONFIRMED", "art": ("scene", "parliament"),
        "headline": "BERLIN SUMMONS MOSCOW'S ENVOY",
        "deck": ("Germany called in Russia's ambassador over its "
                 "Kyiv embassy damage."),
        "source": "Reuters", "banner": "OVER THE KYIV EMBASSY DAMAGE",
    },
    {
        "n": 5, "cert": "CONFIRMED",
        "art": ("kpi", {"big": "10", "big_label": "DEAD",
                        "rows": [("JAYAPURA", 6), ("NDUGA", 4)]}),
        "headline": "PAPUA DEATH TOLL RISES TO 10",
        "deck": ("Six in Jayapura, four in Nduga; Prabowo urged "
                 "civilian protection."),
        "source": "Reuters \u00b7 CNA", "banner": "INDEPENDENCE-DAY UNREST",
    },
    {
        "n": 6, "cert": "CONFIRMED", "art": ("scene", "gavel"),
        "headline": "MUHYIDDIN CLEARED OF SEDITION",
        "deck": ("The ex-PM's charge was withdrawn after a royal "
                 "pardon decree."),
        "source": "Reuters", "banner": "CHARGE WITHDRAWN IN KL",
    },
    {
        "n": 7, "cert": "CONFIRMED",
        "art": ("kpi", {"big": "\u22121.0%", "big_label": "",
                        "rows": [("NIFTY \u22120.86%", 86),
                                 ("GOLD +1.8%", 180)],
                        "show": []}),
        "headline": "SENSEX SLIDES 1%, RUPEE AT RECORD LOW",
        "deck": ("Sensex fell 852 points to 83,630.69; the Nifty "
                 "lost 0.86%."),
        "source": "Hindu BusinessLine",
        "banner": "RUPEE 92.97 \u2014 RECORD LOW",
    },
    {
        "n": 8, "cert": "REPORTED", "art": ("scene", "ship"),
        "headline": "JAPAN BETS \u00a5300BN ON DEEP-SEA MINERALS",
        "deck": ("A government source: \u00a5300bn over five years "
                 "for seabed rare earths."),
        "source": "Kyodo", "banner": "SEABED RARE EARTHS",
    },
    {
        "n": 9, "cert": "CONFIRMED", "art": ("scene", "patrol"),
        "headline": "CHINA FLIES COMBAT PATROL AT SEA",
        "deck": ("An H-6 bomber and two Y-9s flew the patrol; "
                 "Japan scrambled jets."),
        "source": "Kyodo", "banner": "JAPAN SCRAMBLES JETS",
    },
    {
        "n": 10, "cert": "OFFICIAL", "art": ("scene", "pumpjack"),
        "headline": "SERBIA ASKS US FOR NIS WAIVER TIME",
        "deck": ("Belgrade wants a further US waiver for the "
                 "Russian-owned refiner."),
        "source": "Reuters", "banner": "WAIVER EXPIRES 11 DEC",
    },
    {
        "n": 11, "cert": "OFFICIAL", "art": ("scene", "flags"),
        "headline": "SYRIA AID ELIGIBILITY PUBLISHED",
        "deck": ("The determination ran in the Federal Register; "
                 "Damascus welcomed it."),
        "source": "Malay Mail \u00b7 Gulf News",
        "banner": "DAMASCUS WELCOMES IT",
    },
    {
        "n": 12, "cert": "REPORTED", "art": ("scene", "table"),
        "headline": "IMF, WORLD BANK LEFT OFF G20 LIST",
        "deck": ("The IMF and World Bank chiefs are not invited, "
                 "Bloomberg reports."),
        "source": "Bloomberg via Reuters", "banner": "SOUTH FLORIDA SUMMIT",
    },
    {
        "n": 13, "cert": "CONFIRMED", "art": ("scene", "courthouse"),
        "headline": "EX-FIRST LADY'S 5 YEARS UPHELD",
        "deck": ("The court kept her five-year sentence in the "
                 "jobs-for-gifts case."),
        "source": "Japan Times", "banner": "SEOUL SUPREME COURT",
    },
]

# The ALSO tail, stories 14-40: (number, one line, source, chip or None).
BRIEFS = [
    (14, "Mercosur summit opens in Montevideo; Brazil threatens a solo "
         "Canada deal", "MercoPress", None),
    (15, "Meta begins removing under-16 accounts in Australia",
     "NZ Herald", None),
    (16, "Maria Ressa testifies at the ICC on Duterte-era killings",
     "Japan Times", None),
    (17, "Seoul relaunches the panel on colonial-era collaborators' "
         "assets", "Yonhap", None),
    (18, "Japan begins the phased cut of the gasoline subsidy",
     "Kyodo", None),
    (19, "Japan to deploy counterstrike missiles to Hokkaido on 11 Dec",
     "Kyodo", None),
    (20, "Saudi Arabia and Qatar sign a defence agreement",
     "Gulf News", "REPORTED"),
    (21, "Senators: vote on blocking Trump's Saudi nuclear pact "
         "\u201cwithin days\u201d", "AFP", None),
    (22, "BBC loses its appeal in Trump's $10bn defamation lawsuit",
     "Daily Telegraph", None),
    (23, "Max Verstappen to race the Daytona 24 Hours",
     "Japan Times", None),
    (24, "Lyon breaks his silence on being dropped for the NZ Test "
         "series", "NZ Herald", None),
    (25, "U15 Oceania semis set in Auckland: Fiji, Samoa, Australia "
         "advance", "FIBA", None),
    (26, "JSW Steel and Adani among 26 firms chasing critical-mineral "
         "blocks", "Livemint", None),
    (27, "Pension regulator proposes raising the NPS equity cap "
         "to 75%", "Hindu BusinessLine", None),
    (28, "Overnight Russian strike injures nine in Kharkiv",
     "Reuters", None),
    (29, "Russia says it hit two cargo ships near Odesa overnight",
     "Reuters", "CLAIM"),
    (30, "Houthi missile debris hits a Riyadh tower after "
         "interception; four hurt", "Gulf News", None),
    (31, "UNRWA acting head: 70 Gaza staff fired over hit-list fears",
     "The Guardian", None),
    (32, "Seven killed in a shooting outside a Guatemala City "
         "nightclub", "N Globe", "REPORTED"),
    (33, "Apartment fire near Barcelona kills four and injures 13",
     "N Globe", "REPORTED"),
    (34, "Helicopter crashes after takeoff in Florida, killing both "
         "aboard", "N Globe", "REPORTED"),
    (35, "The world crosses 2\u00b0C of warming for the first time "
         "in November", "WireMinute", "REPORTED"),
    (36, "US moves to cut dollar access for a Pakistani bank's UAE "
         "branches", "WireMinute", "REPORTED"),
    (37, "Delhi's air turns severe; AQI tops 300 at several stations",
     "N Globe", None),
    (38, "Paris region enters the flu epidemic phase",
     "N Globe", "REPORTED"),
    (39, "Los Angeles lifts all storm evacuation orders",
     "N Globe", None),
    (40, "Macron: France will build eight more large nuclear reactors",
     "RFI", "REPORTED"),
]

# DATE CHECK: the exclusion audit, as dated segments.
DATE_CHECK = [
    ("WED 2 DEC", "Kyiv's big barrage \u2014 21+ killed, German embassy "
                  "and National Opera hit (today: stories 1 and 4)"),
    ("WED 2 DEC", "NATO ministers meet in Brussels, no consensus"),
    ("WED 2 DEC", "Brazil's Q3 GDP contracts 0.4%"),
    ("TUE 1 DEC", "Warren Buffett dies at 96"),
    ("TUE 1\u2013WED 2 DEC", "Papua's riots begin (today's toll update "
                             "is story 5)"),
    ("MON 30 NOV", "Duterte's ICC trial opens in The Hague"),
    ("NOT YET \u2014 FRI 4 DEC", "US payrolls; India's RBI rate decision"),
    ("NOT USED", "Mauritania boat toll and Alaska M7.4 claim "
                 "(unverified)"),
]

LEGEND = ("CONFIRMED = 2+ outlets \u00b7 OFFICIAL = on the record "
          "\u00b7 REPORTED = one outlet \u00b7 CLAIM = one side's "
          "account \u00b7 Scenes are drawn illustrations, not "
          "photographs \u00b7 Map pins carry story numbers")

MAP_TITLE = "WHERE IT HAPPENED"

# Map pins: story number -> (longitude, latitude, push dx, push dy).
# Pushes move a pin off a crowded true spot; a leader line ties it back.
PINS = {
    1: (30.5, 50.4, -24, -10),   # Kyiv
    2: (77.2, 28.6, 0, 0),        # Delhi
    3: (34.3, 31.4, -20, 6),      # Gaza, pushed over the sea
    4: (13.4, 52.5, 4, -16),      # Berlin, pushed to the Baltic
    5: (140.7, -2.5, 0, 0),       # Jayapura
    6: (101.7, 3.1, 0, 0),        # Kuala Lumpur
    7: (72.9, 19.1, -16, 10),     # Mumbai, pushed over the sea
    8: (139.7, 35.7, 14, 2),      # Tokyo
    9: (126.0, 28.5, 6, 8),       # East China Sea
    10: (20.5, 44.8, 10, -2),     # Belgrade
    11: (36.3, 33.5, 13, -8),     # Damascus
    12: (-80.2, 26.1, -14, 4),    # South Florida
    13: (127.0, 37.6, 2, -14),    # Seoul
    14: (-56.2, -34.9, 0, 0),     # Montevideo
    16: (4.5, 52.1, -18, -2),     # The Hague, pushed to the North Sea
    19: (141.3, 43.1, 6, -10),    # Hokkaido
    23: (-81.0, 29.2, 12, -6),    # Daytona
    25: (174.8, -36.9, -8, 0),    # Auckland
    28: (36.2, 50.0, 26, -6),     # Kharkiv
    29: (30.7, 46.5, -4, 14),     # Odesa, pushed to the Black Sea
    30: (46.7, 24.6, 2, -4),      # Riyadh
    32: (-90.5, 14.6, 8, 10),     # Guatemala City
    33: (2.2, 41.4, -16, 16),     # Barcelona, pushed to the Med
    39: (-118.2, 34.1, 0, 0),     # Los Angeles
    40: (2.35, 48.9, -8, 14),     # Paris
}
