# Warden 3D — pipeline catch before you start

**Use Meshy first for the proof.** Its free output is CC BY 4.0 (commercial with credit), while Tripo's free models are public/non-commercial. Tripo gives more free credits, so it's fine for a throwaway geometry test — just don't ship that file. Meshy's catch: free downloads are limited to untextured Meshy 6 Lite models, so treat this pass as silhouette/geometry proof, not final texture.

**Download two formats, not one:**
1. **GLB** — for Claude / `art/models/warden.glb` and the bake system.
2. **FBX** — for Mixamo. Mixamo's uploader takes FBX, OBJ, or ZIP; it does **not** take GLB. Exporting FBX directly from Meshy/Tripo skips a Blender conversion step Claude's brief didn't mention.

**Check these before rigging (in order):**
- [ ] Right arm is still the cracked-stone pillar fist (not two normal arms)
- [ ] Spire-crown helm reads from front, side, and back
- [ ] Eclipse core is in the split breastplate, not painted on flat
- [ ] Bell + torn tabard survived on the back
- [ ] Arms clear the torso, legs separated, feet visible — Mixamo's auto-rigger wants a neutral, symmetric humanoid, and the pillar fist/tabard are exactly what can confuse it. If rigging fails, it's likely the asymmetry, not you: try placing wrist markers at the fist's base, and if that fails, rig a symmetric version and let Claude swap the fist back as a separate mesh.

**Then:** Mixamo idle / walk / slam / death → first clip FBX With Skin, extra clips Without Skin, 30fps → hand Claude the GLB + clips.

Sources checked Dec 20, 2026:
- Meshy vs Tripo free tiers/licenses: https://vibegamer.io/blog/meshy-vs-tripo-vs-hunyuan-3d
- Mixamo upload formats: https://snapshapy.com/guides/animate-3d-model-mixamo
