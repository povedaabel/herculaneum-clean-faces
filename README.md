# Where to start: 61 clean-face sheets in eight unread scrolls

**Their seeds, a CT-only score to find more, and what 610 blind sheets missed in PHerc0358**

Abel Poveda and Emmanuel Nievas, Argentina. December 2026. [Versión en español](README.es.md).

For a month we grew sheets on home computers and looked for first letters. **We found none.** This repository holds the sheets we would start from today, and what we measured on the way.

## In short

- **Some spots are easy to trace, and here they are.** A CT-only score found 51 sheets out of 2,566, in eight of ten scrolls, that lie on one large continuous papyrus face. Seeds placed on eight of those spots found such a face again 28 times in 61. Random seeds did so 47 times in 2,400.
- **A clean face is not the text.** In PHerc0358, where part of the text is published, we scored 553 blind sheets against a rule written beforehand. Sheets seeded within 10 mm of the text score high three times as often as the rest (7 of 61 against 19 of 492), just under our bar. Five of those seven are clean only on the back, and none lies on the awarded surface.
- **Our seeds missed the text.** In PHerc0358, the 610 sheets we grew blind pass within 3 voxels of only 3.1% of the area that won a First Letters prize. Eight short sheets seeded on that surface, with the same tracer and settings, reach 44.8%.
- **The ink percentage warns late.** Read on the text, our sheets agree with the published ink map (median r of 0.82 over eight sheets). Within 0.1 mm the agreement is gone (0.06 at 10 to 13 voxels), but half of the marked area is still there, and four of the eight sheets mark 8% or more.

## Which open problems it helps

- **Growing surfaces automatically.** Where a sheet starts decides what it follows (section 2). The 61 sheets and their seeds mark places where a grown sheet lies on one continuous face over at least 15% of its area, and `clean_face.py` tells, from the CT alone, whether a new sheet landed on another such place.
- **Telling "no ink" from "no ink recovered yet".** Section 3 measures, in PHerc0358, how far a sheet can sit from the text before Reader V3 loses it: about 5 voxels (47 µm). The ink percentage shows that loss late.

## What you can use

| File | What it gives you |
|---|---|
| `meshes.zip` | 61 sheets with a clean face (51 from the sweep, 10 from re-seeding) as tifxyz, plus the PHerc0358 sheets used below, 26 with a clean face among them |
| `data/clean_face_sheets.csv` | Their seeds and scores, which side faces the scroll axis, and a place number shared by sheets that lie together |
| `data/clean_face_sweep.csv` | Seed and score of all 2,616 sheets in the sweep, so that nobody has to grow them again |
| `code/clean_face.py` | The score: 24 CT planes in, a percentage out, less than a second per sheet on a CPU |
| `code/pherc0358_check.py` | Repeats sections 2 and 3, and measures any sheet of your own the same way: how much of the PHerc0358 text it reaches, and how its ink map compares by distance |
| `data/PHerc0358_blind_sheets.csv`, `code/score_vs_text.py` | Seed, distance to the awarded text and score of every blind PHerc0358 sheet, and the test of section 4 on them |

To try only a few, take the 33 sheets whose clean face looks toward the scroll axis, where text is expected. They lie at 21 places.

## 1. Places where the surface is easy to trace

![CT image and cross-section of a sheet with a high score and one with a low score](figures/fig3_clean_face_examples.png)

*Figure 1. What the score sees. **a, b,** A PHerc0191 sheet where one continuous face, with air in front, covers 41% of the area. **c, d,** A PHerc0358 sheet away from the text, where the largest covers 2.3%. Depth is stretched in the cuts.*

Most of our sheets run through papyrus pressed into one block, with no air to separate the layers. `clean_face.py` looks for the opposite. In the 24 CT planes around a sheet it finds sharp steps from air to papyrus, joins neighbouring ones at nearly the same depth, and reports the largest connected piece as a percentage of the sheet. It uses no ink model.

![Score of every sheet in the sweep, by scroll, with control sheets on top](figures/fig4_sweep.png)

*Figure 2. High scores are rare, and most are in PHerc0826. Each dot is one sheet of 45 generations. Blue: the side facing the scroll axis scores 15% or more. Orange: only the back does. Fifty sheets with an incomplete render are left out.*

We scored seven of the eight short sheets seeded on the PHerc0358 text (section 2; the eighth had drifted off it): 19 to 35%, and in all seven the clean side faces the axis. Five blind sheets 6 to 9 mm away score 1 to 7%. We set the cut at 15% before the sweep.

**A high score is not a sign of text.** It says that the surface is easy to locate. Four sheets on published PHerc0211 text score 2, 5, 14 and 28%, and 18 of our 51 are clean only on the back. Section 4 tests it in PHerc0358.

High scores do cluster. At eight of the spots we grew new sheets from points spread over the first one. Of the 61 seeds we measured, 28 gave a sheet at 15% or more (`data/reseeding.csv`). These sheets overlap, so read it as "the clean patch continues", not as 28 separate finds.

## 2. Where 610 sheets went

![Two maps of the awarded area of PHerc0358 and a curve of area reached against distance](figures/fig1_coverage_PHerc0358.png)

*Figure 3. Our blind sheets cross the awarded text in narrow bands; sheets seeded on it follow it. **a, b,** Parts of the awarded area (outline) that have one of our sheets within 3 or 6 voxels, over the published ink map. **c,** Share of the area reached at each distance, measured along the surface normal.*

Of the 610 sheets, 482 started from random points on the official surface prediction, spread along the height of the scroll. Our pipeline added 128 follow-ups next to sheets with promising ink marks. All were grown with VC3D at step 20: 45 generations (about 17 mm across), or 140 for 28 of them. They add up to 2,625 cm², overlaps included. None used the published surface, which we first opened on 18 December.

| Distance | 610 sheets grown blind | 8 sheets seeded on the text |
|---|---|---|
| 3 voxels (28 µm) or less | 3.1% | 44.8% |
| 6 voxels (56 µm) or less | 5.7% | 68.8% |
| 16 voxels (150 µm) or less | 10.4% | 82.0% |

The eight sheets come from seven seeds taken from the published answer, four of them moved 3 or 8 voxels off it on purpose. This is a diagnosis, not a method for unread scrolls.

It says that the tracer can follow this surface once it starts on it. Finding the start was the problem. Growing longer does not solve it: a 140-generation sheet from one of the same seeds is 2.8 voxels off the text in its first 20 rings and 20.6 beyond ring 110 (medians).

## 3. How far off can a sheet be?

![Agreement with the published ink map and area marked as ink, against distance from the text](figures/fig2_agreement_by_distance.png)

*Figure 4. Agreement with the published map is gone 0.1 mm from the text; much of the marked ink is not. **a,** Pearson r between our Reader V3 map and the published one, by distance between the two surfaces. **b,** Share of the area marked as ink (probability above 0.5). Eight sheets from six seeds; they overlap, so they are not independent.*

We read eight of the seeded sheets with Reader V3, seven short and one long, and compared each, point by point, with the map published by The Greek Library Team. On their own surface our chain gives their map back (r = 0.94).

On the text the median agreement is r = 0.82, with a wide spread between sheets (0.57 to 0.92). It holds to about 5 voxels, drops to 0.46 at 6 to 8 (56 to 75 µm) and is gone at 10 to 13 (0.06). The ink percentage falls later and less: at 10 to 13 voxels the median sheet still marks 6% of its area, against 12% on the text.

A normal-looking percentage is therefore no proof that a sheet is on the text. In the ten unread scrolls, Reader V3 marked at least 5% of the area in one of the two layer orders on 1,811 of the 4,827 sheets we read (38%). We found letters on none.

[offset-sweep](https://github.com/LynnHenry/offset-sweep) measured the same effect by shifting the layers of traced surfaces in PHerc0841 and PHerc1447. Here it appears with real tracing errors, in a third scroll.

## 4. Does the score point to the text?

![Clean-face score of the blind PHerc0358 sheets against the distance from their seed to the awarded text](figures/fig5_score_vs_text.png)

*Figure 5. Near the awarded text, most high scores are backs. **a,** Score of 553 blind sheets against the distance from their seed to the awarded area. **b,** Share of sheets at 15% or more among near and far seeds, with 95% intervals.*

PHerc0358 is the only scroll where we can check this. After a first version of this report we scored its blind sheets: the 582 of 45 generations or fewer, because the score is set for that size. We wrote the rule first. The score *points to the text* if sheets whose seed is within 10 mm of the awarded area reach 15% at least three times as often as the rest, and shuffling the distances within bands of height gives as many near high sheets less than once in 100. It *does not* if the ratio is under 1.5. In between, we cannot tell.

We cannot tell. 553 sheets gave a score (23 renders were incomplete, and 6 sheets that stopped growing early have another size). The eight we had scored before repeated their values to the second decimal.

| Seed to the awarded area | Sheets | At 15% or more | Clean on the axis side | Only on the back | Side not defined |
|---|---|---|---|---|---|
| 10 mm or less | 61 | 7 (11.5%) | 1 | 5 | 1 |
| Farther | 492 | 19 (3.9%) | 13 | 4 | 2 |

The ratio is 2.97 (95% interval 1.3 to 6.8), a hair under the bar. The shuffle is far from it: p = 0.20 to 0.46 for bands of 5 to 20 mm, and never below 0.01. We had not fixed the size of the bands. The count is also tilted in favour of the idea: the eight sheets scored before the rule are all near the text, and two of them are high. Without them the ratio is 2.4 (0.95 to 6.3).

The split by side was not in the rule, and it says more. Of the seven high sheets near the text, five are clean only on the back. Far from it, 13 of 19 are clean on the side that faces the axis. None of the 26 lies on the awarded surface. The two that come closest run parallel to it, 0.4 and 0.7 mm farther from the scroll axis, across 21% and 49% of the awarded area.

Sheets seeded on the text score 19 to 35% (section 1), so the text face is a clean face. But the score did not take blind sheets to it: near the text it found other faces. Only 3.94 cm² of this scroll is published, so we cannot say what the 19 far ones lie on.

`code/score_vs_text.py` repeats these numbers and prints other ways to count.

## 5. Reading them

Two people read 42 sheets blind, in the four rounds that both completed, with rules fixed beforehand: 8 over published text, 8 without it (backs, or surfaces moved off the text) and 26 from the unread scrolls. Some controls appeared twice. A sheet would count only if both readers reported letters and their marks matched to within 0.5 mm: two matches in the first two rounds; one, or a matching line of writing, in the last two. No unread sheet did. The closest, in PHerc1203, had one match where two were needed, and a decoy in the same round had one too.

This is weak evidence of absence. In the last two rounds none of the four sheets over known text passed either, and one reader reported letters on 4 of the 8 sheets without text. With this test we can neither certify letters nor call these places blank.

## 6. What we did not test

- **Whether the 61 sheets lie on text.** Section 4 is one test, in one scroll, against 3.94 cm² of published text. It shows that a high score near text can sit on the back of a layer, or on another layer. It cannot say what the sheets of the unread scrolls lie on.
- Sections 2 to 4 rest on one scroll, and the sheets in figure 4 overlap.
- The 2.0% of high scores describes sheets that our ink pipeline had not read yet, not scrolls in general, and 30 of the 47 random hits are in PHerc0826.
- Scores move a little between computers. We rendered six sheets on a second machine: five changed by 0.3 points or less, and one by 2.8. They move more between two sheets from one seed: 33 seeds of PHerc0358 were grown twice, and their two scores differ by 0.6 points at the median and by 5.5 at most.
- The score counts a ray twice when it meets the same face at two heights. Counting each ray once (`covered_pct`) lowers it by 0.06 points at the median, and by 0.77 at most, in the 31 renders we kept. Three sheets between 15.4 and 15.7% could fall under the line that way: two of the 61 and one of PHerc0358.
- The thresholds in `clean_face.py` were chosen on PHerc0358 (9.362 µm) and used unchanged on the 8.64 µm volumes.

## Repeat the numbers

```
git clone https://github.com/l-pommeret/PHerc0358-first-letters
unzip meshes.zip
pip install -r requirements.txt
python code/pherc0358_check.py --truth PHerc0358-first-letters   # sections 2 and 3, about a minute
python code/clean_face.py sample/PHerc0191_24planes.npz          # expected: largest_pct 69.89, direction -1
python code/score_vs_text.py                                     # section 4, a second
```

To test a sheet of your own against the PHerc0358 text, add `--sheet my_sheet.tifxyz`. To score one, render 24 planes around it (`vc_render_tifxyz` with `--num-slices 24 --slice-step 1 --scale 1`) and pass them to `clean_face.py` as a folder of TIFFs or an array of shape (24, H, W). The columns of each table are described in [data/README.md](data/README.md).

## Built on

- CT volumes and surface predictions: *Vesuvius Challenge - CT Scans of Herculaneum Papyri* (Angelotti, Parsons, Johnson, Dal Prà, Rudolph, Tafforeau, Mirone, Henderson, Schilling, McDonald, Josey, Nader, Parker, Seales), CC BY-NC 4.0.
- PHerc0358 text surface, awarded area and ink maps: The Greek Library Team, [PHerc0358-first-letters](https://github.com/l-pommeret/PHerc0358-first-letters).
- Tracing, rendering and ink inference: VC3D and [villa](https://github.com/ScrollPrize/villa). Ink model: [Reader V3](https://huggingface.co/domenicor046/reader-v3) by Domenico Russo.
- Scroll axes: Vesuvius Challenge open data (PHerc0125, 0826), Alexey Drobkov's [herculaneum-umbilici](https://github.com/AlexeyDrobkovStrikesBack/herculaneum-umbilici), and the catalogue [vesuvius-center-lines](https://huggingface.co/datasets/SharpMeow/vesuvius-center-lines) (PHerc0175A).
- Close relatives: [first-letters-field-notes](https://github.com/cabbry/first-letters-field-notes), another month without letters, with a triage tool for ink readings, and [first-light-pherc0826](https://github.com/millerandmuller/first-light-pherc0826), a documented search of PHerc0826.

## How this was made

We ran the computers (a gaming laptop, two desktop PCs and three CMP 70HX mining cards), took the decisions and did the blind readings. The code, the measurements and most of this text were written by AI assistants (Claude and GPT) under our direction, checking each other's numbers. Sections 1 to 3 were computed again for this report from the stored sheets, maps and logs. Section 4 was measured on 28 and 29 December on one laptop, after a first version of this report, with its rule written down before the run. The re-seeding table and section 5 come from our lab notebook; we measured ten of the re-seeded sheets again and all ten matched.

## Licence

Code: MIT. Meshes, ink maps, CT sample, figures and tables: CC BY-NC 4.0, the licence of the scans they come from.
