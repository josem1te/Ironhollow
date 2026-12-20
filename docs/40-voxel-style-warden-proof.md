# §40 Voxel/pixel-layer style — Warden 3D proof

Style target: Fortnite Mali-style pixelated character — real 3D model,
smooth edges, pixel scanline layers + outline added by the bake.
Concepts in voxel-concepts.zip are design targets for the cast.

Claude's brief: docs/WARDEN-3D-DESIGN.md (commit 35e2f4a) — fallen
lord swallowed by his cathedral. Spire crown helm, armoured left arm,
stone pillar-fist right arm, eclipse core in split breastplate,
wine-red tabard, bronze bell chained between shoulders, gold visor
light, ~2.5x hero height. Phase 2: core cracks, red light in stone.

Pipeline: warden-3d-model-source.webp (front view, plain bg, arms
slightly out) -> Meshy/Tripo -> GLB -> Mixamo rig + idle/walk/slam/
death -> art/models/warden.glb -> Claude swaps block golem, bakes
front/side/back frames through existing system.

Paste to Claude:
```
WARDEN 3D PROOF ONLY, per docs/WARDEN-3D-DESIGN.md.
Attach: warden-3d-model-source.webp + warden-voxel-concept.webp
(style target: smooth 3D model, pixel layers + outline from bake).
If art/models/warden.glb exists, wire it in replacing the block
golem through the existing bake (front/side/back). If it does not
exist yet, STOP and report — do not fake it with sprites.
Preserve: moveset, timings, telegraphs above sprite, parry windows,
phase 2 trigger, saves/grades. Branch + tag first.
Acceptance: Warden in Cast lineup beside a hero at phone scale —
spire crown, pillar fist, eclipse core read instantly; in-fight
idle/walk/slam/death play, no hitch. Report compromises.
Approval before any other character gets this treatment.
```
