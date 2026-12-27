# §42 Toolbox audit (2026-12-27, against v1.33)

Audit only. Nothing was installed, cloned, added or changed in the game. Awaiting Alonzo's decision.

**Result: USE NOW 0, TEST LATER 2, SKIP 8.** The only tool with a clear job here is meshoptimizer, and its likely gain is small: at best a few hundred KB of a 22.3 MB game folder.

## What was checked
- All ten READMEs, licenses and latest releases were read on GitHub on 2026-12-27. No repo is UNVERIFIED.
- Web versions were checked on npm, jsDelivr and the projects' own repos. "gz" sizes are the real files, compressed the way GitHub Pages sends them.
- **Not tested:** none of the tools was run, and nothing was measured on a phone. Phone-performance remarks are judgement unless a number is given.

## Two mismatches with the brief
1. **§41 and the §40c/§40d/§41a run order are not in this repo.** `docs/` stops at §40 (the Warden proof). "§41 native particles" is read here as the particle code the game has today: `glow()` and `burst()`. If §41 is a newer plan, add it to `docs/`. The run order is untouched, because there was nothing to touch.
2. **The game has no GLB files, no GLTFLoader and no `AnimationMixer`.** Meshy FBX files go through our bake pages into a packed `.json` per boss, and `w3lLoad`/`w3lApply` play it. That changes the meshoptimizer and ozz answers.

## What Ironhollow uses today
| System | Today |
|---|---|
| Rendering | three.js r149 as a classic script, one `index.html`, no build step |
| 3D bosses | Warden, Oath, Gravedigger, Kite Knight: 10,806 to 21,149 triangles, 28 to 82 bones |
| Boss animation | Our own sampler: 16-bit rotations at 30 fps, blended with `slerpFlat` |
| Particles | One sprite, one material and one draw call per spark; 137 `burst()` calls in the code; largest fixed burst 34 |
| Movement and collision | Circles, line segments and floor discs (`onGround`, `footwork`, `walls`); at most 4 minions, which walk straight at the hero |
| Noise | No noise library. Random values, seeded where a look must repeat |
| Download | Game folder 22.3 MB: PNG 11.0, WebP 6.7, the four 3D models 3.2 (1.47 MB gz), `index.html` 0.85 |

## The ten tools
| Tool | What it is, and its target | Verdict and the problem it would solve | Web / Three.js path and cost | Replaces or duplicates | Smallest proof |
|---|---|---|---|---|---|
| **1. Wicked Engine** v0.72.156, MIT | A complete C++ engine and editor for Windows, Linux, macOS, iOS, Xbox and PS5 | **SKIP.** Solves no Ironhollow problem | None; web is not on its platform list. Using it means rewriting the game and losing the Pages link | Everything | None |
| **2. Jolt Physics** v5.7.0, MIT | C++ rigid-body physics | **SKIP.** No fight needs simulated bodies. Boss moves, kicks, ledge falls and walls are scripted so they stay fair and readable | Real: npm `jolt-physics` 1.1.2 (MIT). About 885 KB gz (WASM 749 + JS 137), three times our whole `index.html` gz | `onGround`, walls, kick push. Worse: physics can move a boss off its telegraph | None. Reconsider only if a ragdoll death is ever wanted |
| **3. Effekseer** 1808, MIT | A particle editor plus runtimes for many engines, including WebGL | **TEST LATER, conditional.** Possible problem: big effects such as the perfect-parry ring or the Kite Knight's dive landing are built from plain glow sprites. Try a native fix first | Real: EffekseerForWebGL (MIT), not on npm; its README lists 1.80.8 and says new work is moving to EffekseerForWeb. The copy in its repo is about 345 KB gz (WASM 302 + JS 43); the 1.80.8 zip was not measured. Must draw into our low-res target before the pixel pass, then reset three.js state | `glow`, `burst`, `smoke`. It duplicates them, and adds a second renderer plus a separate editor | See "Shortlist 2" |
| **4. Terrain3D** v1.1.0, MIT | A terrain addon for Godot 4 | **SKIP.** Godot only, so it cannot be connected to a Three.js game. Our arenas are small platforms, not landscapes | None | Arena builders | None |
| **5. Voxel Tools** v1.7, MIT | A volumetric terrain module for Godot 4 | **SKIP.** Godot only. It makes diggable terrain; our "voxel look" is a boss surface style that `kVox` already does | None | `kVox`, in name only | None |
| **6. Material Maker** 1.8, MIT | A desktop texture-authoring app built on Godot | **SKIP for now.** Arena floors are coloured slabs and the hub rooms are Alonzo's paintings, so no room is waiting for a tiling texture | No runtime. It would export images: no code cost, but each one adds to the download | Slab colouring in `gothKit`. Its usual smooth, realistic output fights "never smooth-and-clean" and would need pixel-baking | None until an arena needs a texture we can't make in code |
| **7. Recast Navigation** v1.6.0, Zlib | C++ navmesh building and pathfinding | **SKIP.** No mazes or crowds. Bosses circle by script; at most 4 minions walk straight at the hero, and kicking them off ledges is a feature | Real: npm `recast-navigation` 0.44.0 (MIT wrapper). About 212 KB gz | `footwork`, minion chase. Raised walls and the finale's falling floor would force rebuilds mid-fight | None. Reconsider if playtests show minions stuck behind raised walls (not checked here) |
| **8. ozz-animation** 0.17.0, MIT | A C++ skeletal-animation runtime and converters | **SKIP.** One or two skeletons on screen is not a crowd problem | WebAssembly is a tested platform, but there is no npm package: we would write and compile our own bridge | `w3lApply` (not `AnimationMixer`, which we don't use). Would mean redoing the clip timing Alonzo approved | None |
| **9. meshoptimizer / gltfpack** v1.3, MIT | A mesh optimising and compression library, plus a command-line tool for glTF files | **TEST LATER, ranked 1.** Problem: the four 3D boss files are 1.47 MB gz, and each new 3D boss adds 300 to 420 KB | Real: npm `meshoptimizer` 1.3.0, used on our bake page. See "Is it only a build-time tool?" for the runtime part | Our raw packing in `exportLive`/`w3lLoad`. Keeps models, clips and timing | See "Shortlist 1" |
| **10. FastNoise Lite** v1.1.1, MIT | A small noise library with JavaScript and GLSL versions | **SKIP.** No room or effect is short of noise. Fog or ash drift needs a few shader lines, not a library | Real: npm `fastnoise-lite` 1.1.1, 23 KB gz, or pasted GLSL | Seeded random in the arena builders | None |

## The traps, answered
- **Godot plugins:** confirmed. Terrain3D and Voxel Tools only run inside Godot.
- **Jolt, Recast, ozz:** confirmed. All three are good tools for problems our scripted arena fights don't have.
- **Effekseer:** it has to beat native particles, and native hasn't been given a fair try. Every spark is its own draw call today; pooling them into one draw call per effect needs no library.
- **Material Maker:** confirmed. It is an outside authoring app, and its output would still need pixel-baking.

### Is meshoptimizer only a build-time tool?
Not entirely, for this game:
- **gltfpack without compression** needs no decoder, but it outputs GLB. We would have to add GLTFLoader (22 KB gz, and only as a module in r149, while the game uses classic scripts).
- **Compressed output** (`gltfpack -c`, or the library's encoders) needs a small runtime decoder: about 8 KB gz.
- **gltfpack is a poor fit as it stands.** It reads glTF, GLB and OBJ, not our FBX files. It also merges and reorders meshes, while the game finds the sword, lightning and coffin by their exact place in the triangle list (`H.parts`).
- **Best fit:** the library's encoder on our bake page, and its decoder in the game.

### The number it has to beat
Measured on the four shipped models, all gz:

| Version | Total | Kite Knight |
|---|---|---|
| Today | 1,469 KB | 423 KB |
| Same data without the base64 text wrapper | 1,297 KB | 365 KB |
| Simple repacking with **no library** (16-bit positions, stored differences) | 990 KB | 281 KB |

Repacking it ourselves already saves about a third (479 KB). meshoptimizer is only worth a dependency if it clearly beats that. The repacked size is an estimate from a throwaway script: no file was shipped and no decoder was written. Rounding positions to 16 bits moves a point by far less than a pixel at game size.

## Shortlist (one at a time, approval between)
Only two tools earned a place. A third would be padding.

### 1. meshoptimizer 1.3.0
- **Scope:** the Kite Knight only, in the Cast lineup and practice fights. The current file stays, behind a switch.
- **Do first:** the no-library repack of the same model, so there is a fair comparison.
- **Pass, on Alonzo's phone:** flipping the switch in the Cast lineup, Alonzo can't tell which is which, in either look, in any pose. The practice fight starts without a new hitch.
- **Pass, measured by Claude:** file plus decoder is 240 KB gz or less (at least 15% under the 281 KB repack), with no console errors.
- **Fail:** any visible change to the armour, sword or wings, or a smaller saving. Then keep the no-library repack and drop the tool.
- **Undo:** flip the switch, delete two files.

### 2. Effekseer for WebGL, only if native particles fall short
- **Do first:** rebuild one effect natively with pooled particles: the perfect-parry burst.
- **Only if Alonzo still finds it weak:** build the same effect in Effekseer and compare the two on the phone.
- **Pass:** Alonzo picks the Effekseer one without being told which it is, it keeps the pixel look, telegraphs stay on top, and a screen recording shows no new stutter.
- **Fail:** a tie. Native wins ties, because Effekseer costs about 345 KB gz and a second renderer.

## Do not install
| Tool | Reason |
|---|---|
| Wicked Engine | A different engine with no web version |
| Terrain3D | Godot only |
| Voxel Tools | Godot only; terrain, not a boss look |
| Jolt Physics | About 885 KB gz, and physics fights scripted, fair telegraphs |
| Recast Navigation | No pathfinding problem to solve |
| ozz-animation | No ready web package; would replace approved clip timing |
| Material Maker | No arena needs its textures; smooth output fights the look |
| FastNoise Lite | Nothing in the game needs it |

## Drafts for the #1 recommendation (NOT APPLIED)
To be added only if the proof passes.

**`CLAUDE.md`, under Architecture:**
```
- **Model compression (meshoptimizer 1.3.0, MIT, pinned):** the bake pages compress each live 3D boss with meshoptimizer's encoder; the game unpacks it in `w3lLoad` with `vendor/meshopt_decoder.cjs`. The decoder is the only runtime part. Encode each `H.parts` range separately and never merge or reorder across ranges, because the sword, lightning and coffin are found by index range. No mesh simplification without Cast lineup approval. `MESHOPT=false` loads the uncompressed files. Upgrade the version only in a pass of its own.
```

**`CREDITS.md` (new file; the repo has none yet):**
```
## Third-party software
- meshoptimizer 1.3.0 (model compression), https://github.com/zeux/meshoptimizer
  MIT License. Copyright (c) 2016-2026 Arseny Kapoulkine
  The full license text ships beside the decoder in vendor/.
```
Three.js r149 (MIT) and the Meshy models should be credited in the same file before release, whatever happens with this audit.

## Sources
- Repos: [Wicked Engine](https://github.com/turanszkij/WickedEngine), [Jolt Physics](https://github.com/jrouwe/JoltPhysics), [Effekseer](https://github.com/effekseer/Effekseer), [Terrain3D](https://github.com/TokisanGames/Terrain3D), [Voxel Tools](https://github.com/Zylann/godot_voxel), [Material Maker](https://github.com/RodZill4/material-maker), [Recast Navigation](https://github.com/recastnavigation/recastnavigation), [ozz-animation](https://github.com/guillaumeblanc/ozz-animation), [meshoptimizer](https://github.com/zeux/meshoptimizer), [FastNoise Lite](https://github.com/Auburn/FastNoiseLite)
- Web versions: [JoltPhysics.js](https://github.com/jrouwe/JoltPhysics.js), [EffekseerForWebGL](https://github.com/effekseer/EffekseerForWebGL), [recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js), [gltfpack README](https://github.com/zeux/meshoptimizer/blob/v1.3/gltf/README.md)

## Result of proof 1 (2026-12-27, v1.34; Alonzo: "Run the test")
**meshoptimizer fails and is not added.** Both versions were packed from the same rounded data by `art/pipeline/kite_pack.html`:

| Kite Knight, gz | Size |
|---|---|
| Today | 426 KB |
| Our own repack, no library | **222 KB** |
| meshoptimizer 1.3.0 | 215 KB, plus an 8 KB decoder |
| meshoptimizer, best settings tried (its rotation filter) | about 207 KB by adding up the parts, plus the decoder |

- The repack came out better than the 281 KB estimate, because bones that never move in a clip are now stored once. The literal "240 KB or less" line was met by both, but the point of that line was to beat the repack by 15%, and meshoptimizer beats it by about 3% with its decoder counted.
- The repack is in the game for the lineup and practice fights, with a File button in the lineup to flip to the original. Colours, bone weights and part ranges are identical; the worst point in any clip moves 0.0045 units on a 5-unit-tall boss.
- Still open: Alonzo's phone check. The CLAUDE.md and CREDITS drafts above are not needed.

**STOP: Effekseer (shortlist 2) and any rollout to the other bosses need their own approval.**
