# Sources and audit — Thursday 3 December 2026 (stage-2 update pass)

This file records where every printed fact came from and what the
stage-2 re-audit changed. Stage 1 was built in the evening JST from
intraday figures; stage 2 ran after the UTC day closed: intraday
figures were swapped for official closes, late US stories were added,
and the whole page was re-checked story by story against primary
first reports dated in UTC. The last submission before the deadline
(2026-12-05 09:00 JST) is the final version.

## Leads

1. **Kyiv mall strike (updated).** The mall toll is 4 killed / 26
   wounded, per the capital police via Interfax-Ukraine and the
   Kyiv city military administration via Rubryka. (Citywide, Mayor
   Klitschko put the day at 5 killed / 31 injured; the page prints
   the mall figure, which is the story.) Stage 1 printed "7+
   wounded" from the first hours; the wrap-up figure replaces it.
2. **India delimitation (unchanged).** Rajya Sabha 177–65 over the
   162 two-thirds line; Lok Sabha 363–166 the day before.
   The Statesman · Economic Times · News18.
3. **Epstein files bill (NEW lead).** The Senate passed the Epstein
   Files Transparency Act II by unanimous consent on Wednesday
   3 Dec (Reuters; WSJ notes it cleared Wednesday morning), a day
   after the House voted 419–4. The bill goes to President Trump;
   victims, state attorneys general and members of Congress may sue
   over withheld files; about 2.5 million pages remain unpublished;
   the White House told CNN on Thursday it would "review" it.
   Sources printed: Reuters · CNN.

## Featured changes

- **Card 7 rebuilt on closes (fix 1 + wrap-up audit).** Stage 1's
  "-1.0% / NIFTY -0.86%" were Wednesday 2 Dec's closing moves,
  carried into Thursday's page by a live blog. Thursday's actual
  closes (Moneycontrol · The Hindu · Informist): Sensex 83,367.37,
  -0.31%; Nifty 25,648.50, -0.08%; a third straight fall ahead of
  Friday's RBI decision; the rupee closed at a record-low 92.97.
  The card now carries the verified closes: big figure the
  Sensex close 83,367, bars for Nifty -0.08% and gold +2.17%
  (the day's market digest).
  The U+2212 minus signs are gone: that glyph is absent from every
  font the page uses and rendered as a tofu box on the stage-1
  card. render.py now QA-fails any glyph outside the verified
  coverage set.
- **Mercosur promoted (was brief 14).** Foreign and economy
  ministers opened the 69th summit in Montevideo on Thursday
  (MercoPress, Reuters-sourced; Reuters' summit preview confirms
  the Thursday ministerial, the first Mercosur–EU Trade Council
  meeting, and that presidents follow Friday, when Milei takes the
  rotating chair). Headline says ministers, not leaders.
- **Bolivia Zúñiga (NEW).** Juan José Zúñiga was sentenced on
  Wednesday 3 Dec in La Paz to 15 years for the June 2024 armed
  uprising. AFP · BBC.
- **Huang testimony (NEW).** Nvidia's Jensen Huang testified to
  the Senate Banking Committee on Thursday 3 Dec for over three
  hours, conceding for the first time in public that Nvidia chips
  had been smuggled into China; the committee voted to authorize a
  subpoena for Commerce Secretary Howard Lutnick if he does not
  appear on 17 Dec. USA Today (live coverage) · Bloomberg.
  (Intraday NVDA moves were reported inconsistently, -1.3% vs
  -0.76%; no NVDA percentage is printed.)
- **Ressa promoted (was brief 16).** Maria Ressa concluded her
  ICC testimony for the Duterte defence on Thursday 3 Dec; the
  presiding judge said her integrity was never challenged.
  Inquirer · Philstar (also ABS-CBN, GMA, Rappler).
- **Gaza demoted from lead 3 to brief 28 — the day's one
  exception brief.** The storm's substance began Wednesday 2 Dec
  (Al Jazeera's dated reporting; the five-year-old drowned
  Wednesday; the 20,000-tent figure was the Government Media
  Office's Wednesday report via UNifeed). The genuine Thursday
  development — the media office's statement raising the toll to
  22,500 tents, with the IOM's Thursday warning — is what the
  brief headlines. Sources: Arab News · UNifeed. The stage-1
  numbers-strip cell "20,000 TENTS" was replaced by the Epstein
  House vote.
- **Serbia NIS demoted to brief 32** (procedural "requests"
  shape, per the verb filter).
- **G20 guest list demoted to brief 33.** Date verified as
  Wednesday 3 Dec after all (Bloomberg reported it Wednesday;
  Reuters' story is datelined 3 Dec; the World Bank told Reuters
  it had not received an invitation; the IMF's Georgieva will not
  attend; the summit is 14–15 Dec at Trump National Doral). It is
  a non-event shape, so it sits in the tail. Source stays
  "Bloomberg via Reuters".
- **China East China Sea patrol (was featured 9) removed to
  DATE CHECK.** The H-6 + two Y-9 flights were the afternoon of
  2 Dec (Japan Joint Staff); the only 3 Dec item is Tokyo's
  "will remain alert" statement (Reuters). Not a 3 Dec event.
- **Syria eligibility (was featured 11) removed to DATE CHECK.**
  The determination was signed 20 Nov and published in the
  Federal Register on Wednesday 2 Dec.

## Briefs: trace-backs and fixes (CM10)

- **UBL (brief 29).** Traced back from WireMinute to Reuters,
  which first reported on Wednesday 3 Dec that the Treasury /
  FinCEN moved to cut dollar access for United Bank Limited's
  UAE branches over $775M in alleged Iran shadow-banking flows
  since January 2024. The $775M figure is now printed.
- **Delhi (brief 30).** Genuine 3 Dec: CPCB's overall AQI was
  307 on Thursday morning ("very poor"; Sirifort 395). Stage 1's
  "turns severe" was wrong — 307 is the "very poor" band, not
  "severe" — and its source is now the primary institution,
  CPCB, not N Globe.
- **Africa fill (revision 1).** Stage 1 carried no African story
  at all. Two verified 3 Dec items now close the region floor:
  the Cairo meeting of the Like-Minded Group for Sudan —
  diplomats from 20+ countries and institutions, EU statement,
  reported 3 Dec by Anadolu and Addis Standard (brief 34) — and
  the AU–UK high-level dialogue in London on Thursday 3 Dec,
  where the AU Commission and the UK renewed their partnership
  MoU and London pledged $20M to AUSSOM in Somalia (AU Commission
  statement; brief 35). Candidates checked and rejected as
  prior-day: Kenya oil launch (2 Dec), IMF–Niger disbursement
  (IMF release dated 2 Dec), Ghana CPI (2 Dec), South Sudan
  fighting (AFP, 2 Dec), Senegal–TikTok letter (2 Dec; the
  removals are 4 Dec), Nigeria election funding (Reuters, 2 Dec),
  DR Congo Ebola vaccine trial (first jabs Mon 30 Nov), Ethiopia
  Reporter ban lift (1 Dec), ECOWAS on Guinea-Bissau (27 Nov),
  UAE's Quad withdrawal and Khartoum's welcome (both 2 Dec).

## Removed to DATE CHECK (revision 2: prior-day trace-backs)

- Saudi–Qatar defence pact (was brief 20): signed **Mon 1 Dec**
  in Riyadh (Saudi Press Agency, via Al Jazeera's photo caption
  dated 1 December 2026; announced Tue). Stage 1's 3 Dec dating,
  taken from Gulf News, was wrong. This overrides the stage-2
  brief's original suggestion to promote #20: the evidence says
  remove, and it is removed.
- BBC appeal (was brief 22): the Eleventh Circuit denied the
  BBC's mandamus petition on **Tue 1 Dec** (Bloomberg Law,
  published 2026-12-01T22:30Z).
- Guatemala nightclub shooting (was brief 32): **Tue night
  1 Dec** local, seven killed (AFP, datelined 2 Dec).
- Barcelona apartment fire (was brief 33): early hours of
  **Wed 2 Dec**, Sant Boi de Llobregat; 4 killed, 13 injured
  (Reuters, 2 Dec).
- Florida helicopter crash (was brief 34): **Wed 2 Dec**,
  8:34 a.m. ET, Jefferson County; Robinson R66, both aboard
  killed (FAA preliminary report issued 3 Dec).
- Paris flu bulletin (was brief 38): Santé publique France's
  bulletin was published **Wed 2 Dec** (Île-de-France and
  Hauts-de-France in epidemic phase).
- 2°C story (was brief 35): AFP's analysis of Copernicus data
  was published **Wed 2 Dec** (November averaged 2.05°C above
  pre-industrial — the first month above 2°C; 28 Nov hit 2.3°C).
- Los Angeles evacuations (was brief 39): the storm and the
  orders were 1–2 Dec; the city's order ran to 8 a.m. Wednesday
  2 Dec, so the "lifts orders" line belongs to 2 Dec.

## The six visual / QA fixes

1. **Tofu (card 7).** U+2212 replaced by ASCII formatting; the
   card rebuilt as a chart of closes; render.py's consistency
   QA now rejects any glyph outside the fonts' verified
   coverage (U+2212 / U+2248 / U+25BC are absent from all seven
   page fonts — checked against their cmaps).
2. **Pin collapse.** Stage 1's PINS included twelve briefs.
   PINS now holds exactly the featured thirteen, and the QA
   fails the build if the pin set ever differs from the
   featured set. Washington carries two pins (stories 3 and
   12), pushed apart NW / SE.
3. **Timeline honesty.** Stage 1's band printed one wire's
   transmission times (03:05 / 04:10 / 07:15 / 08:14) as if they
   were event times. The band now uses day-part labels —
   OVERNIGHT (Kharkiv), MORNING (Kyiv mall), MIDDAY (Mercosur
   opens), AFTERNOON (Senate passes the Epstein bill — Wednesday
   morning ET), EVENING (India's upper house, evening IST;
   the Lutnick subpoena vote, 13:16 ET per USA Today's live
   blog) — and no unverified clock time is printed.
4. **Brightening.** The Berlin (parliament) scene preset moves
   chamber → dusk and the gavel preset night → chamber, one
   step each; the two cards flagged in review (old #4, old #6)
   sit on those presets.
5. **Scene clipping.** Middle-tier scenes are now painted on a
   separate layer and pasted back only inside the picture box —
   the clip is enforced by the renderer (2026-12-04 safety fix),
   along with the kpi ≤2 bars, ≤5 white diagrams in the middle
   tier, and hemicycle ≥50 seats checks, all in consistency QA.
6. **DATE CHECK** was rebuilt to name every exclusion above.

## Region tally (36 stories)

Africa 2 · E. Europe 4 · W. Europe 2 · S. Asia 6 · SE Asia 3 ·
E. Asia 6 · Middle East 3 · N. America 5 · Latin America 2 ·
Oceania 3. Every macro region ≥2 (Oceania ≥1 required); featured
slots from outside Europe / North America / the Middle East:
India ×2, Papua, Malaysia, Korea, Mercosur, Bolivia and Ressa —
8 of 13.

## Stage-1 sourcing retained for unchanged stories

Lead 2 and featured 4, 5, 6, 8, 9 (old 13) and the surviving
briefs keep their stage-1 verification, recorded in the stage-1
version of this file (git history, commit eba1396). Two stage-1
sources were aggregators and are gone from the page: WireMinute
(old briefs 35, 36) and N Globe (old briefs 32, 33, 34, 37, 38,
39) — every one of those stories was either traced to a primary
source (UBL → Reuters, Delhi → CPCB) or removed on the date
evidence above. No source cell is blank anywhere on the page;
the QA enforces both rules.
