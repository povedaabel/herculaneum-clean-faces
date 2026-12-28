# Tables

Coordinates are full-resolution voxels (x, y, z) of the masked volume named in the `volume` column. Bucket path:
`<scroll>/volumes/<volume>.zarr` in `s3://vesuvius-challenge-open-data`. Sheets are named as VC3D named them.

`plus` and `minus` are the two directions along the mesh normal dP/dU x dP/dV. `plus_pct` is the score of the face that
has air on the low side of that normal and papyrus on the high side.

**clean_face_sheets.csv** - the 61 sheets in `meshes.zip`
- `found_by`: `sweep` or `reseeding`. `seeding`: `random`, `automatic follow-up` or `next to a hit`.
- `place`: sheets whose centres are linked by steps of 1,000 voxels or less share a number.
- `largest_pct`, `plus_pct`, `minus_pct`: score of the sheet and of each side, in % of the sheet.
- `axis_side`: the side that faces the scroll axis in at least 80% of the nodes; `mixed` below that; `unknown` when the
  published axis does not reach the height of most of the sheet. `axis_agreement_pct` is that share of nodes.
- `recto_pct`, `verso_pct`: the score of the side that faces the axis and of the other one.
- `height_vox`: median distance along the normal from the mesh to the clean face.

**clean_face_sweep.csv** - all 2,616 sheets of the sweep, one row each. `status` is `incomplete render` for the 50 sheets
without a valid score. `sheet_area_cm2` counts mesh cells; `valid_pct` is the share of the image with CT data;
`machine` is one of our four graphics cards.

**clean_face_controls.csv** - scores of 19 sheets on or near published text.

**reseeding.csv** - new seeds at eight high-scoring spots, from our lab notebook. Values are the scores of the sheets,
highest first. Ten were measured again with `clean_face.py` and matched: 33.0, 24.8 and 17.5 (site 1), 53.9, 53.6 and
28.5 (site 3), 35.8 and 26.5 (site 5), 44.1 and 36.1 (site 8). `5.1/14.9` is one seed grown twice.

**PHerc0358_blind_sheets.csv** - the 610 blind sheets: seed, size, distance from the seed to the awarded area, and share of
that area within 3, 6, 8 and 16 voxels. The 18 that pass within 60 voxels of it are in `meshes.zip`.

**PHerc0358_coverage.csv**, **PHerc0358_agreement_by_distance.csv** - written by `code/pherc0358_check.py`. In the second,
`r_low95` and `r_high95` bound r within one sheet, from resampling blocks of 2 x 2 mm of the published chart.

**reader_v3_marks.csv** - share of area above probability 0.5 in 4,827 sheets from the ten unread scrolls, for the two
layer orders. These are marks of the model, not letters. Seeds are missing for the sheets we no longer list.
