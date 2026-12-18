# Imported characters

Use a fresh working directory. ROOT points to the parent of assets. Use trusted local GLB, glTF or binary FBX assets with permission to use them. For glTF keep the .bin and all textures in their original relative folders. For FBX use embedded textures or preserve paths. Never run scripts from an asset pack.

## Inspect and animate

Python 3 launches background Blender (tested on 4.3.2) with factory settings and auto-execution disabled. It uses the BLENDER executable path, blender on PATH or the standard Mac app. Rendering a baked take needs only the normal Adamator toolchain.

```bash
model="$ROOT/assets/officer-base.glb"
python3 "$ROOT/scripts/import_actor.py" "$model" check.json --inspect
cat check.json
```

Check mesh names, skins, bone names, actions, texture dimensions and warnings. The bundled adult officer faces negative Y with Z up. He has a rest skeleton and no recorded action. Try a local head turn, then check the render and adapt the pose for the scene.

```bash
cat > turn.json <<'JSON'
{"0":{"Head":[6,-24,0]},"18":{"Head":[8,-20,0]},"46":{"Head":[-3,21,0]},"71":{"Head":[1,18,0]}}
JSON
python3 "$ROOT/scripts/import_actor.py" "$model" turn.act --height 1.84 --rest --pose turn.json --frames 72
export ADAMATOR_ACTOR="$PWD/turn.act"
bash "$ROOT/scripts/still.sh" "$ROOT/assets/casting.cpp" full.png 0
bash "$ROOT/scripts/still.sh" "$ROOT/assets/portrait.cpp" preview.png 0 36 71
```

- For an animated source omit --rest and --pose to keep the active motion. For one skeleton, --action 'exact name' selects a listed rig action. Use --start for a source frame offset. --frames counts output samples at 24000/1001 fps, default one. Allow for source fps when choosing a range. Review the first, middle and last frame.
- For a custom track, keys are zero-based output frames. Values are bone-local XYZ rotations in degrees relative to rest, eased using quaternion interpolation. They replace the named bones' rotations. Omit --rest to leave other bones animated. Match the source's local axes and names. A mesh without a skeleton can move as one object but needs rigging for joint motion. No automatic retargeting.
- --height sets rest height in meters. Import centers XY and grounds the feet once, retaining subsequent root motion. Check scale and orientation manually for crouched characters or accessory meshes. Remove unrelated geometry before import.
- Each new take creates .act and same-stem .json. Use fresh names. Bake just the needed frames. Cache size grows by 24 bytes per vertex per frame plus shared geometry and textures. Keep the original model and pose data for edits. Reuse the cache for new cameras, lights and depth passes.

## Stage and finish

Copy a scene into the working directory. Include actor.hpp and call `actor::place(path, position, heading, key, scale, loop)` from stage() for each actor. Use only locally generated .act caches. Defaults are origin, zero radians, current frame, unit scale and hold last. Pass an explicit zero-based key for timing offsets. Use max(0,frame-offset) for a delayed start. A negative key means current frame. Set loop true only for cyclic motion. The current obj transform applies to placements.

Use sun and actor::back as normalized light directions, with actor::keyColor, actor::fill and actor::rimColor as RGB gains. For optional soft background and bloom, follow portrait.cpp. Set optics::focus to the camera-space distance after look(). Check contact shadows, clothing intersections, eyelines, limb contact and readable silhouettes before rendering. Stage contact shadows manually. Depth output skips optical effects.

The renderer supports fixed triangle topology, smooth vertex normals, active UV coordinates, simple base colors or color images, alpha cutouts and scalar roughness and metalness. Complex shader graphs, normal maps, layered transparency, texture transforms and cloth simulation will not transfer exactly. Missing base images or UVs normally stop baking. Repair paths or use --allow-missing only for a disclosed rough check. Deformation is baked, so modify the source or pose and reimport for a new performance.

## Cast reference

Keep a stable ID per character and increment the revision when the model or costume changes. Use the existing character sheet and source mesh when available. Use stylized, understated anatomy. For ears, form a tapered fold in the head mesh, avoiding stacked oval shapes. Do not project a reference photograph onto the face.

Make the technical sheet from the same model as the video, grounded in a neutral stance facing negative Y. Supply the actual model height in meters, six material colors, name, wardrobe and revision. Height is a scene scale, not a biographical measurement. The supplied officer is the Mark Mireles reenactment design for Strip Mall Sensei. Example using Python 3, C++17, FFmpeg and Inkscape, with Barlow Condensed and Inter preferred for labels.

```bash
python3 "$ROOT/scripts/import_actor.py" "$ROOT/assets/officer-base.glb" uniform.act --height 1.84 --rest
python3 "$ROOT/scripts/sheet.py" uniform.act sheet.png --name 'Mark Mireles' --variant 'Patrol uniform' --id 'SMS 001' --revision '02' --height 1.84 --palette 192B42 2D3743 171B21 998571 DEAA5F CB9976
```

Inspect all four full figures and both head angles for clipping and wardrobe continuity. Adjust a copy of assets/turnaround.cpp and pass --scene if proportions differ. Use --series for another show. Check label fit for longer names. Save the sheet with the matching model privately for future shots.

### SMS 002, The Suspect, revision 01

Use assets/suspect-base.glb for the lean adult character with a tied red paisley bandana, open red shirt, white ribbed tank, cuffed denim and low-top shoes. Keep the 1.80 m scale alongside the 1.84 m officer. The two rigs share 26 bone names but have different rest proportions. Adjust wrist, shoulder and floor contacts for the actual pose. The clothes follow the skeleton. Check loose shirttails when the hips flex. The original sheet is SMS-002-Character-Sheet-V01.png.

```bash
python3 "$ROOT/scripts/import_actor.py" "$ROOT/assets/suspect-base.glb" suspect.act --rest
python3 "$ROOT/scripts/sheet.py" suspect.act suspect-sheet.png --name 'The Suspect' --variant 'Red bandana' --id 'SMS 002' --revision '01' --height 1.80 --palette AD292C C91D2E EDECE7 303D4F 171B22 BC8363
```
