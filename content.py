# -*- coding: utf-8 -*-
"""Structured content for the one-day news page of Thursday 3 December 2026.

Stage-2 update pass: figures swapped to the day's closes, the wrap-up
re-audit applied (see SOURCES.md).  Every fact below was verified for
this build against the day's wire reporting and is recorded, with its
sourcing, in SOURCES.md.  This file holds only data: headlines, decks,
figures, the brief tail, the audit footer and the map pins.  All
drawing lives in render.py.
"""

MASTHEAD = "THE WORLD IN ONE DAY"
DAY_LINE = "THURSDAY 3 DECEMBER 2026"
SUBHEAD = ("Russia strikes a Kyiv mall \u00b7 Senate orders Epstein "
           "files out \u00b7 India redraws its parliament")
REGION_LINE = ("36 STORIES \u2014 AFRICA 2 \u00b7 E. EUROPE 4 \u00b7 "
               "W. EUROPE 2 \u00b7 S. ASIA 6 \u00b7 SE ASIA 3 \u00b7 "
               "E. ASIA 6 \u00b7 MIDDLE EAST 3 \u00b7 N. AMERICA 5 "
               "\u00b7 LATIN AMERICA 2 \u00b7 OCEANIA 3")

# The day in numbers: (figure, caption) pairs for the dark strip.
NUMBERS = [
    ("4", "KILLED IN THE KYIV MALL STRIKE"),
    ("177\u201365", "RAJYA SABHA PASSES DELIMITATION"),
    ("419\u20134", "HOUSE BACKS EPSTEIN FILES RELEASE"),
    ("10", "DEAD IN PAPUA UNREST"),
    ("\u00a5300BN", "JAPAN DEEP-SEA RARE-EARTH PLAN"),
    ("92.97", "RUPEE CLOSES AT A RECORD LOW"),
]

# One-row timeline: (day-part, label) for the day's principal moments.
# Exact clock times are printed only when a primary source verifies
# them; otherwise the band names the part of the day (UTC).
TIMELINE = [
    ("OVERNIGHT", "KHARKIV STRIKE, NINE HURT"),
    ("MORNING", "KYIV MALL STRUCK, 4 KILLED"),
    ("MIDDAY", "MERCOSUR SUMMIT OPENS"),
    ("AFTERNOON", "SENATE PASSES EPSTEIN BILL"),
    ("EVENING", "INDIA OKAYS SEAT REDRAW"),
    ("EVENING", "LUTNICK SUBPOENA VOTED"),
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
        "deck": ("A Russian missile hit a shopping centre in the "
                 "capital on the third straight day of attacks. "
                 "Police said four people were killed and 26 wounded "
                 "at the mall."),
        "why": ("Day three of the strikes on the capital \u2014 and "
                "the embassy damage has pulled Berlin in too "
                "(story 4)."),
        "source": "Interfax-Ukraine \u00b7 Rubryka",
        "stats": [("4", "KILLED"), ("26", "WOUNDED"),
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
        "banner": "DELIMITATION PACKAGE \u2014 RAJYA SABHA",
    },
    {
        "n": 3, "cert": "CONFIRMED", "kind": "hemicycle",
        "place": "WASHINGTON, US",
        "headline": "SENATE PASSES EPSTEIN FILES BILL",
        "deck": ("The Senate passed the Epstein Files Transparency "
                 "Act II by unanimous consent, a day after the House "
                 "voted 419\u20134. It goes to President Trump; "
                 "victims may sue over withheld files."),
        "why": ("Some 2.5 million pages are still unpublished, and "
                "the White House will not say whether Trump will "
                "sign."),
        "source": "Reuters \u00b7 CNN",
        "seats": [("FOR", 419), ("AGAINST", 4)],
        "big": "419\u20134",
        "note": "SENATE: UNANIMOUS CONSENT",
        "banner": "EPSTEIN FILES TRANSPARENCY ACT II",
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
        "art": ("kpi", {"big": "83,367", "big_label": "",
                        "rows": [("NIFTY -0.08%", 8),
                                 ("GOLD +2.17%", 217)],
                        "show": []}),
        "headline": "INDIA STOCKS SLIP A THIRD DAY",
        "deck": ("Sensex -0.31%, Nifty -0.08% at the close; rupee "
                 "at a record-low 92.97."),
        "source": "Moneycontrol \u00b7 The Hindu",
        "banner": "AHEAD OF FRIDAY'S RBI CALL",
    },
    {
        "n": 8, "cert": "REPORTED", "art": ("scene", "ship"),
        "headline": "JAPAN BETS \u00a5300BN ON DEEP-SEA MINERALS",
        "deck": ("A government source: \u00a5300bn over five years "
                 "for seabed rare earths."),
        "source": "Kyodo", "banner": "SEABED RARE EARTHS",
    },
    {
        "n": 9, "cert": "CONFIRMED", "art": ("scene", "courthouse"),
        "headline": "EX-FIRST LADY'S 5 YEARS UPHELD",
        "deck": ("The court kept her five-year sentence in the "
                 "jobs-for-gifts case."),
        "source": "Japan Times", "banner": "SEOUL SUPREME COURT",
    },
    {
        "n": 10, "cert": "CONFIRMED", "art": ("scene", "flags"),
        "headline": "MERCOSUR OPENS ITS MONTEVIDEO SUMMIT",
        "deck": ("Ministers opened the 69th summit as Brazil "
                 "pushed joint trade talks."),
        "source": "MercoPress \u00b7 Reuters",
        "banner": "LEADERS FOLLOW ON FRIDAY",
    },
    {
        "n": 11, "cert": "CONFIRMED", "art": ("scene", "gavel"),
        "headline": "BOLIVIA JAILS EX-GENERAL 15 YEARS",
        "deck": ("A La Paz court jailed Juan Jos\u00e9 Z\u00fa\u00f1iga "
                 "for the June 2024 armed uprising."),
        "source": "AFP \u00b7 BBC", "banner": "THE 2024 UPRISING CASE",
    },
    {
        "n": 12, "cert": "CONFIRMED", "art": ("scene", "table"),
        "headline": "HUANG ADMITS CHIPS REACHED CHINA",
        "deck": ("Nvidia's chief conceded chip smuggling; "
                 "senators voted to subpoena Lutnick."),
        "source": "USA Today \u00b7 Bloomberg",
        "banner": "SENATE BANKING HEARING",
    },
    {
        "n": 13, "cert": "CONFIRMED", "art": ("scene", "courthouse"),
        "headline": "RESSA ENDS ICC TESTIMONY, PRAISED",
        "deck": ("Maria Ressa ended her ICC testimony; the bench "
                 "vouched for her integrity."),
        "source": "Inquirer \u00b7 Philstar",
        "banner": "THE HAGUE \u2014 DUTERTE CASE",
    },
]

# The ALSO tail, stories 14-36: (number, one line, source, chip or None).
BRIEFS = [
    (14, "Meta begins removing under-16 accounts in Australia",
     "NZ Herald", None),
    (15, "Seoul relaunches the panel on colonial-era collaborators' "
         "assets", "Yonhap", None),
    (16, "Japan begins the phased cut of the gasoline subsidy",
     "Kyodo", None),
    (17, "Japan to deploy counterstrike missiles to Hokkaido on 11 Dec",
     "Kyodo", None),
    (18, "Senators: vote on blocking Trump's Saudi nuclear pact "
         "\u201cwithin days\u201d", "AFP", None),
    (19, "Max Verstappen to race the Daytona 24 Hours",
     "Japan Times", None),
    (20, "Lyon breaks his silence on being dropped for the NZ Test "
         "series", "NZ Herald", None),
    (21, "U15 Oceania semis set in Auckland: Fiji, Samoa, Australia "
         "advance", "FIBA", None),
    (22, "JSW Steel and Adani among 26 firms chasing critical-mineral "
         "blocks", "Livemint", None),
    (23, "Pension regulator proposes raising the NPS equity cap "
         "to 75%", "Hindu BusinessLine", None),
    (24, "Overnight Russian strike injures nine in Kharkiv",
     "Reuters", None),
    (25, "Russia says it hit two cargo ships near Odesa overnight",
     "Reuters", "CLAIM"),
    (26, "Houthi missile debris hits a Riyadh tower after "
         "interception; four hurt", "Gulf News", None),
    (27, "UNRWA acting head: 70 Gaza staff fired over hit-list fears",
     "The Guardian", None),
    (28, "Gaza tent toll rises to 22,500 as rain batters the camps "
         "a second day", "Arab News \u00b7 UNifeed", "REPORTED"),
    (29, "US moves to cut dollar access for Pakistan's UBL over "
         "$775m in alleged Iran flows", "Reuters", "REPORTED"),
    (30, "Delhi's air stays 'very poor'; AQI hits 307 on Thursday "
         "morning", "CPCB", None),
    (31, "Macron: France will build eight more large nuclear reactors",
     "RFI", "REPORTED"),
    (32, "Serbia asks Washington for more time on the NIS sanctions "
         "waiver", "Reuters", None),
    (33, "US leaves the IMF and World Bank chiefs off its G20 guest "
         "list", "Bloomberg via Reuters", "REPORTED"),
    (34, "Diplomats from 20+ countries meet in Cairo on Sudan's war "
         "and a ceasefire", "Anadolu", None),
    (35, "AU and UK renew their partnership; London pledges $20m to "
         "the Somalia mission", "AU Commission", None),
    (36, "Kim Jong Un wraps up his China state visit with a tour "
         "of Tianjin", "Reuters", None),
]

# DATE CHECK: the exclusion audit, as dated segments.  Stories whose
# substance belongs to an earlier day are named here, not headlined.
DATE_CHECK = [
    ("WED 2 DEC", "Kyiv barrage kills 21+ (today: 1, 4); Gaza storm "
                  "starts (follow-up: 28); China Sea patrol flies; "
                  "Syria aid ruling published; Paris flu phase opens; "
                  "LA storm orders lifted; November tops 2\u00b0C"),
    ("TUE 1 DEC", "Saudi-Qatar pact signed in Riyadh; BBC appeal "
                  "bid denied; Buffett dies at 96"),
    ("TUE 1\u2013WED 2 DEC", "Guatemala shooting, Barcelona fire and "
                             "Florida crash kill 13; Papua's riots "
                             "begin (toll update: 5)"),
    ("MON 30 NOV", "Duterte's ICC trial opens in The Hague "
                   "(testimony ends today: 13)"),
    ("NOT YET \u2014 FRI 4 DEC", "US payrolls; India's RBI rate "
                                "decision"),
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
# The pin set is exactly the featured thirteen (leads + middle tier).
PINS = {
    1: (30.5, 50.4, -24, -10),   # Kyiv
    2: (77.2, 28.6, 0, 0),        # Delhi
    3: (-77.0, 38.9, -14, -6),    # Washington, pushed NW of the city
    4: (13.4, 52.5, 4, -16),      # Berlin, pushed to the Baltic
    5: (140.7, -2.5, 0, 0),       # Jayapura
    6: (101.7, 3.1, 0, 0),        # Kuala Lumpur
    7: (72.9, 19.1, -16, 10),     # Mumbai, pushed over the sea
    8: (139.7, 35.7, 14, 2),      # Tokyo
    9: (127.0, 37.6, 2, -14),     # Seoul
    10: (-56.2, -34.9, 0, 0),     # Montevideo
    11: (-68.2, -16.5, 0, 0),     # La Paz
    12: (-77.0, 38.9, 14, 10),    # Washington, pushed SE over the bay
    13: (4.5, 52.1, -18, -2),     # The Hague, pushed to the North Sea
}
