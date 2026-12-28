---
name: church_3d_model
description: Turn church architectural floor plans and chair dimensions into a to-scale 3D model with arranged seating, an interactive phone-safe viewer, GLB export, floor visuals and a walkthrough video.
---

# Church 3D Model

Use when the user sends church/auditorium architectural plans (PDF) and chair
sizes and wants the building in 3D with chairs arranged.

## Workflow
1. Read every plan sheet. Render PDFs to images and extract: hall length/width,
   stage zone (choir/altar/pastors widths), ancillary block, structural bays,
   column positions, entrance door positions, gallery shape/depths.
2. Record chair facts: centre-to-centre width, depth, height, recommended row
   spacing. Never guess silently - state assumptions (wall height, stage
   height, roof, finishes) when no elevations/sections are supplied.
3. Cost seating options before building: balanced / maximum / spacious, with
   exact seat counts, row pitch and clear passing gap (pitch minus chair
   depth). Tell the user honestly: 1.0m rows = people must stand to pass;
   1.2m rows = easiest passing. Let the user choose.
4. Respect the user's own sketch over the architect's chair drawing when they
   send one. Keep walkways aligned with entrance doors and columns inside
   walkways, never inside seating blocks.
5. Build one parametric geometry source (boxes/cylinders in metres, x from
   altar to rear, y up, z across width) and derive everything from it:
   still renders, GLB, and the single-file HTML viewer, so counts never drift.
6. Verify counts in code with assertions (e.g. ground + galleries + stage).
7. Deliver: interactive viewer (drag rotate, pinch zoom, view buttons,
   walkthrough tour, optional light music), GLB, separate labelled top-view
   picture per floor, and a downloadable MP4 walkthrough (H.264/AAC,
   faststart, captions) for WhatsApp/Facebook.
8. Phone safety: single self-contained HTML, no external assets, WebGL
   fallbacks, capped pixel ratio, 44px tap targets, loading/error message so
   it never shows blank. If Safari does not appear as an open option on
   iPhone, host the exact viewer as a tap-to-open page instead of resending
   the file. Never call it fixed until the user tests on their own phone.
9. Colour/label corrections from the user are final (e.g. red chairs are for
   the pastors, not the choir). When the user says remove something (people,
   seats), remove it from model, viewer, GLB and video alike.

## Reference build
Beautiful Gate Parish, Warri: hall 25.375m x 21.55m, stage zone 6.15m,
chair 560mm wide / 720mm deep / 1000mm high. Final: ground 362 blue chairs
(1.2m rows, 8/17/8 blocks, 1m walkways, 2.5m cross walkway at entrances),
first floor gallery 156 with media box in front, second floor 171,
24 red pastors' seats - 713 chairs total. Blue block walls, blue roof,
blue pillars. Architect-plan variant: 350 congregation (centre straight,
sides diagonal) + 36 choir + 30 pastors = 416, with the warning that
diagonal blocks waste corners, block side doors and put pillars in seating.
