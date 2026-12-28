# Church 3D Model

To-scale 3D model of the proposed temporary church auditorium for
RCCG Beautiful Gate Parish, Warri, built from the architectural floor plans,
plus a reusable skill for turning church plans + chair sizes into a 3D model
with arranged seating.

## Contents
- `skill/SKILL.md` - the Church 3D Model skill (workflow, seating maths,
  phone-safe viewer rules)
- `viewer/index.html` - interactive 3D viewer, single self-contained file.
  Open in Safari/Chrome: drag to rotate, pinch to zoom, Walkthrough and
  Music buttons included. Works offline.
- `scripts/` - parametric Python builders (geometry, viewer, per-floor
  visuals, 350-chair architect-plan variant). Requires numpy and Pillow.

## The building
- Hall 25.375m x 21.55m, stage zone 6.15m, ancillary block behind the stage
- Ground floor: 362 blue congregation chairs, 1.2m rows (480mm passing gap),
  8/17/8 blocks, 1m walkways, 2.5m cross walkway at the side entrances
- First floor gallery: 156 chairs, media box in front, chairs behind it
- Second floor gallery: 171 chairs
- Stage: 24 red pastors' seats, band instruments, pulpit, altar
- Total: 713 chairs. Blue block walls, blue roof, blue pillars
- Architect-plan variant: 350 congregation + 36 choir + 30 pastors = 416

Wall heights, roof form and finishes are stated assumptions - no elevations
or sections were supplied with the plans.

## License
MIT
