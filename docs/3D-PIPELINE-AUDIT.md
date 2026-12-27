# §44 3D pipeline tools audit (2026-12-27, against v1.38)

Audit only. Nothing was installed, downloaded, added as an MCP server or changed in the game. No Meshy credits were spent. Awaiting Alonzo's decision.

**Result: one proof is worth running now, and it needs no MCP server.** Blender can run without its window, as a Python package, and Claude can drive it directly. That could thin out our boss meshes. UniRig is a conditional second. Poly Haven waits until an arena needs it. Hunyuan3D and MapAnything are skips.

**Bigger than any of the five:** Meshy's docs now list four-legged rigging. That may solve the Slag Hound's main problem with the account Alonzo already pays for.

## How to read this
- **[read]** = the official page was opened. **[search]** = seen only through a search summary of the official site, because this session's network blocks it. Confirm those before relying on them. **UNVERIFIED** = not established.
- Blocked for direct reading: huggingface.co, blender.org, polyhaven.com, docs.meshy.ai, map-anything.github.io, 3d.hunyuan.tencent.com.
- No tool was run. Judgements are marked as such.

## Where the brief and the project differ
1. **"This machine" is a cloud container, not Alonzo's PC.** The PC couldn't be reached from this session, so its Blender, GPU, memory and disk are UNVERIFIED.
2. **§40c, §40d, §41a, §42b and §43 are not in this repo.** The §42 audit is `docs/TOOLBOX-AUDIT.md`. The waiting order below uses the open work the repo does record.
3. **Meshy is reached here through its plugin's command-line tool, not a remote MCP server.** The rule is the same: show the cost and get a yes before each generation.

## Environment facts
| Fact | Cloud container (read today) | Alonzo's PC |
|---|---|---|
| Blender | Not installed | UNVERIFIED |
| GPU and VRAM | None found | UNVERIFIED |
| Python / Node / uv | 3.13.18 / 22.24.0 / 0.11.32 | Python 3.12 and no Node, per repo notes; uv UNVERIFIED |
| CPU / memory | 4 cores / 15 GB | UNVERIFIED |
| Free disk | 60 GB reported; the real allowance per session may be lower | UNVERIFIED |

**Meshy pipeline today:** Alonzo's Meshy model, then a rig and clips as FBX (Mixamo bone names), then a bake page per boss, then a packed file the game plays itself. The balance was 3,379 credits earlier today.

**The four 3D bosses, measured today:**
| Boss | Triangles | Bones | Clips | File, gz |
|---|---|---|---|---|
| Warden | 20,516 | 44 | 7 | 398 KB |
| Oath | 19,824 | 34 | 6 | 351 KB |
| Gravedigger | 10,806 | 28 | 7 | 297 KB |
| Kite Knight | 21,149 | 82 | 7 | 426 KB (222 KB repacked, on test) |

About two thirds of the Warden's unpacked file is mesh and the rest is mostly animation. So halving his triangles can save about a third of the file at most, not half.

## Ranking
| Rank | Tool | Verdict | Why |
|---|---|---|---|
| 1 | Blender | **Adopt-proof, without an MCP server** | Mesh thinning and checks we can't do today |
| 2 | UniRig | **Test later, conditional** | Only if Meshy's four-legged rig fails on the Slag Hound |
| 3 | Poly Haven | **Test later** | Safe license, but no arena is waiting for a texture |
| 4 | Hunyuan3D | **Skip** | License bars showing its output in the EU, UK and South Korea |
| 5 | MapAnything | **Skip** | Measures real places; we invent ours |

---

## 1. Blender, and the two Blender MCP servers

**They are two different projects.**
| | Community: MCP for Blender | Official: Blender Lab MCP server |
|---|---|---|
| Version | 2.7.0, renamed from `blender-mcp` [read] | 1.0.3, 11 September 2026 [search] |
| Made by | One independent maintainer, not affiliated with Blender [read] | The Blender project's own Lab [search] |
| License | GPL-3.0-or-later; versions up to 2.3.4 were MIT [read] | GPL-3.0-or-later [search] |
| Needs | Blender 3.0+, Python 3.10+, uv [read] | Blender 5.1+ [search] |
| Connection | Socket on `localhost:9876`. Remote access is opt-in, with no password or encryption [read] | Local TCP socket [search]; port and authentication UNVERIFIED |
| Runs any Python | Yes, `execute_blender_code` [read] | Yes; its page warns there are no guards and suggests a virtual machine [search] |
| Safe mode | `BLENDER_MCP_SAFE_MODE=1`, **off by default** [read] | None found; UNVERIFIED |
| Telemetry | Usage record **on by default**; `DISABLE_TELEMETRY=true` stops it. Prompts, code and screenshots only if opted in [read] | UNVERIFIED |
| Without a window | Not documented [read] | Yes, `_for_cli` tools [search] |

**Which should we adopt? Neither for now.** Both mainly pass Python from Claude to Blender. Claude can already do that directly with `bpy`, Blender's own Python package: version 5.3.1 is on PyPI for Python 3.13, the version in this container (a 427 MB download). That means no socket, no add-on and no telemetry from an MCP server.

If Alonzo later wants to watch Claude work in Blender on his PC, use the **official** server, on copies of files. If the community one is ever used instead, set `BLENDER_MCP_SAFE_MODE=1`, `DISABLE_TELEMETRY=true` and `BLENDERMCP_NO_UPDATE_CHECK=1`, keep remote access off, and don't use its one-line install script.

1. **Output and cleanup:** it edits meshes; it doesn't invent them. The result still goes through our bake page and packed format.
2. **Overlap:** Meshy's Remesh also reduces triangles, for 5 API credits [search]. Whether it keeps an existing rig and its weights is UNVERIFIED. Blender can thin an already rigged mesh. The bake pages already handle clips, colours and the look.
3. **Cost:** 427 MB to download, more once unpacked. No GPU needed for mesh edits. No credits. **Build-time only: 0 bytes added to the game.**
4. **License:** Blender's GPL covers the program, not the models made with it (general knowledge; blender.org couldn't be opened to quote it). No territory limit or in-game credit is known. Never ship `bpy` itself.
5. **Risk:** scripts can read and write any file they can reach. Contain it with copies in a scratch folder, a tag first, and no `.blend` files from strangers.
6. **Proof:** see Proof 1.

**What Blender could win here**
| Job | Verdict |
|---|---|
| Thinning meshes to a budget | **Test this.** The voxel look redraws the Warden as about 5,400 cubes, so half his triangles may be invisible work |
| Checking clips and poses | Small win; the bake pages already show them |
| UV and texture baking | Little use; live bosses are coloured per point in code |
| Arena props | Not now; arenas are built in code and load nothing |
| Render checks | No; the game itself is the honest check |

**What Claude can already do without it:** load FBX files in the browser, pose and recolour them, build rigid props, pack files, and take phone-size screenshots. It has no good tool for reducing a rigged mesh.

---

## 2. UniRig
Read: the GitHub main branch (it has no numbered releases), and its named successor, SkinTokens.

1. **Output and cleanup:** a skeleton and skin weights for a mesh you already have [read]. No animation clips are described. We would still need clips, a bake page and packing.
2. **Overlap:** two-legged characters are covered by Meshy and Mixamo. UniRig's extra is animals and odd shapes; its own example is a giraffe [read].
3. **Cost:** an NVIDIA GPU with at least 8 GB, Python 3.11, and CUDA packages its own README warns are troublesome to install [read]. SkinTokens needs 14 GB [read]. Neither can run in this container. Download size UNVERIFIED. **Build-time only: 0 bytes added.**
4. **License:** code MIT [read]. Checkpoint MIT, trained on Articulation-XL2.0, which is CC BY 4.0 [search]. No territory or user limit found. No in-game credit appears to be required for a rig it makes, but credit it anyway.
5. **Risk:** many third-party packages, and model files that may be able to run code when loaded (UNVERIFIED for these files). Contain it in a separate environment with no logins, on copies.
6. **Proof:** see Proof 2.

**Who actually needs it?**
| Character | Needs UniRig? |
|---|---|
| Slag Hound (four legs) | **Maybe.** Meshy's four-legged rig comes first |
| Storm Wyrm (wings, tail) | Only if it ever becomes 3D |
| Crimson Seraph (wings) | Probably not: a two-legged rig plus wing bones in code, as on the Kite Knight |
| Kite Knight | No, already solved that way |
| Warden, Oath, Gravedigger, Colossus, gatekeepers | No, they stand on two legs |

**Bone names:** no naming standard is documented [read]. The Mixamo names our bake pages expect would need a hand-made map for each creature.

**Where would clips come from?** Mixamo is humanoid only, so they would be hand-keyed in Blender or posed in code. This is the expensive part, and UniRig doesn't help with it.

**What Meshy now offers instead** [search]: four-legged rigging with a walk and a run included, plus library clips made for four-legged rigs. Listed API prices are 1 credit for a rig check, 5 for a rig and 3 per clip.
- The installed Meshy tool's help still says "textured humanoid", so this needs a check before anyone counts on it.
- Whether the library has a usable pounce, bite or death is UNVERIFIED.

---

## 3. Poly Haven
Read: the API terms on GitHub (no version or date shown). Asset pages came through search only.

1. **Output and cleanup:** photo-based textures, sky images and models. Each would need shrinking, desaturating, limiting to a few colours, and pixel treatment.
2. **Overlap:** arena floors are drawn in code and the hub is Alonzo's paintings. §42 found no arena waiting for a tiling texture, and that hasn't changed.
3. **Cost:** free, no GPU. This one **does** add bytes to the game. Suggested budget: one 512 px tile per arena, 60 KB or less, colour only. That is a target, not a measurement; the file listing couldn't be read.
4. **License:** CC0, so commercial use is fine with no credit required [read in the API terms; license page by search]. No territory limit. Don't claim authorship.
5. **API terms:** send a User-Agent naming the app [read]. The brief asks for no live API in the shipped game, and that is the right call: live use would also require telling players where the content comes from [read]. Numeric rate limits: none stated. **Naming the project in that header would reveal its name to an outside service, so Alonzo should approve the wording first.**
6. **Risk:** low. Images only, fetched once and checked in. Avoid `.blend` files, which can carry scripts.

**What fits**
| Use | Assets seen [search] |
|---|---|
| Cathedral floor | `monastery_stone_floor`, `slate_floor_02`, `slate_floor_03` |
| Walls | `castle_wall_slates`, `castle_wall_varriation` (their spelling) |
| Roofs | `roof_slates_03` |
| Iron | "Rusty Metal 02" to "05" and "Rusty Metal Grid" in the metal category |
| Night sky light | `rogland_moonlit_night`, `courtyard_night`, `laufenurg_church` |
| Props | Not established; skip, because ours are built in code |

Skip the sky images too: they light realistic materials, which our look doesn't use.

**Keeping the look:** use a photo only as a source of cracks and wear, never as the finished surface. Reduce it to the arena's own stone colours, remove any red (attack warnings own it), and keep the slab outlines drawn in code.

**Smallest proof, if ever wanted:** one floor tile on the Eclipse Cathedral behind a switch. Pass: Alonzo prefers it on his phone without being told which is which, the Warden's warnings read as well as before, and it costs 60 KB or less. Fail: delete the tile and the switch.

---

## 4. Tencent Hunyuan3D
Read: Hunyuan3D 2.1 (13 June 2025), the newest open-weight release found, plus 2.0 and its multi-view version, 2mv. Newer versions such as 3.1 appear on Tencent's paid cloud [search]; no open weights were found for them.

1. **Output and cleanup:** a textured mesh (GLB or OBJ) [read]. No rig and no clips. It would still need thinning, a rig, clips, a bake and packing.
2. **Overlap:** nearly all of it duplicates Meshy, which also covers rigging and clips.
3. **Cost, stated VRAM** [read]: 

| Version | Shape | Texture | Both |
|---|---|---|---|
| 2.1 | 10 GB | 21 GB | 29 GB |
| 2.0 | 6 GB | not stated | 16 GB |

   This container has no GPU, so it can't run here. 2.1 also needs Python 3.10, CUDA 12.4 packages and compiled extensions. Tencent's cloud lists 20 credits for a standard 3.1 generation plus 10 for multi-view [search]. **Build-time only: 0 bytes added.**
4. **License: this is the blocker.** The 2.1 license excludes the European Union, United Kingdom and South Korea, and says you must not "use, reproduce, modify, distribute, or display" the model **or its output** there [read]. The game is on a public web page, so a boss made with it would be shown in those places. The 2.0 license has the same terms [read]. There is also a separate license needed above 1 million monthly users, and a ban on using outputs to improve other AI models. "Powered by Tencent Hunyuan" is encouraged, not required. Terms for the paid cloud version are UNVERIFIED. This is a reading of the text, not legal advice.
5. **Risk:** compiled code and large model files. The 2.0 example server listens on every network address with no login shown; 2.1 defaults to this machine only and needs a key [read]. Telemetry UNVERIFIED.
6. **Smallest proof:** none recommended. A result we liked couldn't ship.

**One honest comparison with Meshy, same front and back pictures:** 2.1 takes **one** picture. Only the older 2mv takes front, left and back views [search]. Meshy takes several views directly, at 20 to 30 credits [search, listed for a model that retires on 28 January 2027; the newer model's price is UNVERIFIED]. Quality wasn't compared, because nothing was run.

**When would it beat Meshy?** For throwaway shape studies that are never published, on a PC with a strong GPU, once Meshy credits run out. Not for anything that ships.

---

## 5. Meta MapAnything
Read: v1.1.3 (17 July 2026).

1. **Output and cleanup:** depth, camera positions and a cloud of 3D points from photos, exportable as GLB or COLMAP files [read]. No game-ready mesh, UVs or collision are described. An arena would need surface building, hole filling, heavy thinning, UVs and hand-made collision: more work than building it in code.
2. **Overlap:** none, but no need either. Our arenas are circles, bridges and platforms with exact fight measurements.
3. **Cost:** Python 3.12 and PyTorch. About 1 billion parameters [search]; GPU needs aren't stated. Impractical in this container. **Build-time only: 0 bytes added.**
4. **License:** code Apache 2.0. The `map-anything` checkpoint is CC BY-NC 4.0, **not usable for a commercial game**. `map-anything-apache` is Apache 2.0, and Meta names it as the one for commercial use [read]. No territory limits found. Rights to the photos and the building scanned are a separate question.
5. **Risk:** downloads its model from Hugging Face, and its viewers open local web ports. Telemetry UNVERIFIED.
6. **Smallest proof:** none recommended. Nothing we own is a set of photos of a real place.

**What would we scan?** A real ruined church Alonzo photographed himself, and only for proportions. Ordinary photos give almost the same benefit.

**Any use beyond reference scans?** One idea: rough depth from a hub painting for better light and shadow. It is built for photos, and the hub's walk-behind layers already work, so it isn't worth a pass.

---

## Shortlist, in run order

### Proof 1: thin the Warden's mesh with Blender, no MCP server
- **Asset:** a copy of `art/models/warden-anim.fbx`. He is the best test because his voxel look is approved and his smooth look is there to compare.
- **Do:** install `bpy` in a throwaway environment, thin him to about half, keep the skeleton and all 7 clips untouched, and export through the existing bake page to a **new** file. Cast lineup only, behind a switch.

| Measure | Today | Pass |
|---|---|---|
| Triangles | 20,516 | 10,500 or fewer |
| File, gz, same packing | 398 KB | 300 KB or less |
| Clips | 7 | 7, same lengths and bone movement |
| Shape | Spire crown, stone fist, eclipse core, bell | All still read at 844×390 and 390×844 |
| Look | Approved voxel | Alonzo can't tell which is which on his phone |
| Credits | 0 | 0 |

- **Fail:** any miss. Then delete the new file, the switch, the script and the environment.
- **Honest limit:** our own repack nearly halved the Kite Knight's file with no new tool. If Alonzo approves that, roll it out first, then measure this proof against the repacked Warden. The 300 KB line would then become "at least 20% under the repacked file".

### Proof 2: UniRig, only if Meshy can't rig a four-legged model
- **First, outside this audit:** once the Slag Hound's concept is approved, try Meshy's four-legged rig on its model. If that works, **this proof is cancelled.**
- **Needs:** an NVIDIA GPU with 8 GB or more. Check Alonzo's PC before anything else. Renting one would be a separate cost to approve.
- **Asset:** a copy of the Kite Knight's model, because we already have a good 82-bone rig to compare against.
- **Pass:** every limb and wing gets a sensible bone chain, our existing poses can be mapped across without tearing at phone size, the packed file is no larger than today's 426 KB, and setup plus rig takes under half a day.
- **Fail:** delete the environment, the model files and the output. The Hound then gets a hand-built skeleton in code, as the Kite Knight's wings did.

## What each proof must wait behind
Section numbers can't be matched, because those briefs aren't in the repo. If they exist, add them to `docs/` and this order should be checked against them.

| Proof | Waits for |
|---|---|
| 1. Blender | Alonzo's answer on the Oath's voxel look, then the Gravedigger's; then the Kite Knight file comparison (§42's open test) and any repack rollout |
| 2. UniRig | Everything above, the Slag Hound's concept and model, and a failed Meshy four-legged rig |

## Drafts for the top recommendation (NOT APPLIED)
Add only if Proof 1 passes.

**`CLAUDE.md`, under Architecture:**
```
- **Mesh thinning (Blender as a Python package, bpy 5.3.1, build-time only):** `art/pipeline/thin_mesh.py` reduces a rigged FBX on a copy, then the boss's bake page exports it as usual. Never ship bpy or load it in the game. Keep bone names, skin weights and clips unchanged, and keep `H.parts` ranges (sword, lightning, coffin) as separate meshes. Every thinned boss goes through the Cast lineup for approval, with the old file kept behind a switch. No Blender MCP server is used.
```

**`CREDITS.md` (new file; the repo has none yet):**
```
## Tools used to make the art
- Blender 5.3.1 (mesh optimisation), https://www.blender.org, GNU GPL v3 or later. Not included in the game.
```

**Separately, before release:** credit Meshy for the four models whatever happens here. The repo's notes say its free-tier output is CC BY 4.0, which makes the credit a requirement for any model made on the free tier. Terms for paid-plan output are UNVERIFIED and should be read on Meshy's site.

## Sources
- MapAnything: [repo](https://github.com/facebookresearch/map-anything), [releases](https://github.com/facebookresearch/map-anything/releases), [license](https://github.com/facebookresearch/map-anything/blob/main/LICENSE), [model page (search)](https://huggingface.co/facebook/map-anything)
- Blender MCP, community: [repo](https://github.com/ahujasid/mcp-for-blender), [terms](https://github.com/ahujasid/mcp-for-blender/blob/main/TERMS_AND_CONDITIONS.md), [PyPI](https://pypi.org/project/mcp-for-blender/)
- Blender MCP, official (search): [page](https://www.blender.org/lab/mcp-server/), [repo](https://projects.blender.org/lab/blender_mcp), [releases](https://projects.blender.org/lab/blender_mcp/releases)
- Blender Python package: [bpy on PyPI](https://pypi.org/project/bpy/)
- Hunyuan3D: [2.1 repo](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1), [2.1 license](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE), [2.0 repo](https://github.com/Tencent-Hunyuan/Hunyuan3D-2), [2.0 license](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE), [2mv (search)](https://huggingface.co/tencent/Hunyuan3D-2mv), [cloud pricing (search)](https://www.tencentcloud.com/document/product/1300/78937)
- UniRig: [repo](https://github.com/VAST-AI-Research/UniRig), [license](https://github.com/VAST-AI-Research/UniRig/blob/main/LICENSE), [SkinTokens](https://github.com/VAST-AI-Research/SkinTokens), [model card (search)](https://huggingface.co/VAST-AI/UniRig), [training data (search)](https://huggingface.co/datasets/Seed3D/Articulation-XL2.0)
- Poly Haven: [API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md), [API readme](https://github.com/Poly-Haven/Public-API), [license (search)](https://polyhaven.com/license), [stone textures (search)](https://polyhaven.com/textures/stone), [metal textures (search)](https://polyhaven.com/textures/metal)
- Meshy (search): [changelog](https://docs.meshy.ai/en/api/changelog), [rigging](https://docs.meshy.ai/en/api/rigging), [pricing](https://docs.meshy.ai/en/api/pricing)

**STOP: nothing gets installed or downloaded until Alonzo approves a proof.**
