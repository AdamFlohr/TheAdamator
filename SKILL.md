---
name: the-adamator
description: Create and revise cinematic documentary graphics, animated 3D charts, textured rigged GLB, glTF and FBX characters, procedural figures, shot blocking, depth maps, camera moves and 4K B-roll using The Adamator. Use for the crime hall, the Bentley chase, Kickoff animation, depth passes and revisions to shots from the earlier Bentley engine.
---

# The Adamator

Locate this directory as ROOT. Use Python 3, a C++17 compiler, FFmpeg with libx264 and ffprobe. Set CXX if needed. Keep source assets intact and work on a fresh copy. Default to silent 16:9 at 23.976 fps (exactly 24000/1001). Use native 3840×2160 for finished cinematic graphics unless another size is requested. Deliver just the requested versions.

## Review the scene before exporting

Default to a still review before spending time or credits on any video export. For a new scene or a change to its appearance, make a representative PNG from the actual scene, show it in chat and wait for the user's go-ahead. For movement show opening, middle and end frames together. For multiple setups include each important angle. A requested change means make revised stills. If the user explicitly wants to skip review or already approved this setup, proceed directly. Do not submit to a paid service unless separately requested. Avoid promising a specific credit cost.

For actor scenes, point ADAMATOR_ACTOR at the motion cache if needed. Use one command below. The frame numbers are zero-based. These examples assume 192 frames. The hall scene uses its own --still option below.

```bash
bash "$ROOT/scripts/still.sh" take01.cpp composition.png 96
bash "$ROOT/scripts/still.sh" take01.cpp camera.png 0 96 191
```

Keep the scene, camera, framing, lighting, frame clock, model revision and pose cache consistent between preview and export. Upon approval deliver the verified video link first. For new or revised recurring characters include a matching 4K character sheet next, following references/characters.md. Reuse the existing sheet if the character is unchanged. Keep each cast member's model, costume and revision consistent across future scenes.

## Export choices

- For editing masters, use .mov for Apple ProRes 422 HQ at 10-bit 4:2:2. The renderer preserves shaded channels at 16 bits until conversion. Use .mp4 for H.264 at 8-bit 4:2:0. At 4K, target 90 Mbps with a 100 Mbps VBV maximum. Measured averages vary with content and clip length. Smaller H.264 checks use CRF 16. Keep depth passes in .mp4 at CRF 11. Choose one final format unless both are requested.
- Use FFmpeg with libx264, prores_ks, prores_metadata and ffprobe. Keep the shared adamator_video.py in assets/hall. Both renderers use the same encoder and verify the dimensions, frame count, exact frame rate, Rec. 709 tags and codec before publishing files.
- Time cuts by frame and compute seconds as frame × 1001 / 24000. An eight-second nominal shot is 192 frames (8.008 seconds), with the second half starting at frame 96. Do not convert through 24 fps or duplicate frames.
- Keep individual animations with the user. Update the external backup only on explicit request.

## Documentary graphics

Use the hall scene for the approved violent-crime chart or as a starting point for physical data graphics. Copy the entire hall folder, including fonts. Use Pillow for the labels and NumPy for ProRes compositing. Run the following from a fresh work directory.

```bash
cp -R "$ROOT/assets/hall" take01
python3 take01/render.py 'test-{frame}.png' --width 960 --still 0 54 110 174
python3 take01/render.py move.mp4 --width 960 --start 48 --frames 24
python3 take01/render.py master.mov --width 3840
# Alternative 4K H.264 delivery
python3 take01/render.py delivery.mp4 --width 3840
```

- Inspect representative frames before rendering. Use --start and --frames to review a change at its original time. The supplied shot spans frames 0 through 191. Set ADAMATOR_THREADS to limit CPU workers, which default to six or the number of available threads if lower.
- In scene.cpp adjust camera() for the path and lens, stage() for geometry, and render() for depth of field, light shafts, dust and highlight bloom. Use freestanding geometry, contact shadows and floor reflections. Start close along a row, widen focus as the camera pulls back and hold the final graph long enough to read. Keep camera-tracked text sharp by adding it after diffusion in render.py.
- For new data verify the source and units. Edit rates.hpp and adjust the labels, date range, endpoint annotations and source in render.py. Check the scale, bar count, geometry and projected label coordinates together. Read assets/hall/data.md for the original series. Use a zero baseline for bars.
- Keep the hall renderer with its own raster.hpp and render.py. Use the separate shell command below for actor scenes and depth passes.

## Character shots

Follow the still review above before running video commands. Keep silhouettes, eyelines and spatial continuity clear. Use simple colors and geometry for blocking.

```bash
cp "$ROOT/assets/starter.cpp" take01.cpp
# Edit the copy to match the requested blocking.
bash "$ROOT/scripts/render.sh" take01.cpp draft01.mp4 8 draft
bash "$ROOT/scripts/render.sh" take01.cpp master.mov 8 4k
```

- For the Bentley chase, copy assets/bentley.cpp instead. It uses assets/bentley.hpp. Default to the approved 4 s windshield shot and 4 s passenger close-up. Set closeUp=false to recover the previous wider angle. Copy the header alongside the scene if changing its geometry.
- For a new scene, replace stage() and camera() in the starter. Reuse the actor controls below. Use a single world and clock across cuts. Place characters relative to their vehicle or set. Distinguish viewer left from actor left. Lock positions before changing framing.
- For a revision, use the last editable scene if available. Change camera() alone for a different angle unless additional scenery is exposed. Keep previous takes separate. Preserve the editable scene and any customized headers with the preview for future revisions.

## Imported characters

For supplied models and detailed close-ups, read references/characters.md. Inspect first, then bake skeleton poses, motion and base-color textures with scripts/import_actor.py and render with actor.hpp. Prefer a self-contained rigged GLB. For Mark's stylized faceless officer (SMS 001, revision 02), use the 26-bone assets/officer-base.glb with integrated ear folds and a custom pose track. For the recurring red-bandana suspect (SMS 002), use assets/suspect-base.glb. Use assets/casting.cpp for full-body checks and assets/portrait.cpp for cinematic close-ups. Blender runs in the background for import only. Do not substitute a procedural figure for a requested import without disclosing the problem.

For a requested animation deliver an actual verified video. Keep character files and project-specific renders private. Only publish or back up externally when explicitly requested.

## Procedural character detail

For procedural blocking use medium-poly actors by default. Keep sets and props simple. For an exact repeat of the original low-poly Bentley or starter, choose low for both color and depth. This changes the figures independently of render resolution.

```bash
ADAMATOR_DETAIL=low bash "$ROOT/scripts/render.sh" take01.cpp low01.mp4 8 draft
ADAMATOR_DETAIL=medium bash "$ROOT/scripts/render.sh" take01.cpp medium01.mp4 8 draft
```

- Both assets/starter.cpp and assets/bentley.cpp honor this switch. Assets copied before the upgrade need the updated actor code. The seated figures in assets/cast.hpp share geometry with the standing figures.
- For full-body gestures, copy assets/rehearsal.cpp. This example directly uses the medium figures. It demonstrates alternating planted steps, head turns, a wave, a blink and a camera cut at four seconds. Keep it as a reference for adjusting motion.
- Include human.hpp and call `human::figure(body,mark,heading,pose)` inside stage(). Use a local floor mark, heading in radians, Z up and forward along negative Y. Set human::Body height in meters, adjust shoulders, waist, hips and build as multipliers near 1, and choose jacket, pants, complexion, hair and longHair.
- Set human::Pose stride and lift between -1 and 1. Use wave and blink from 0 to 1. Set wavingSide to -1 or +1 for local X. The fields headTurn, nod, turn and lean use radians. Use armSwing, armOut, elbowFlex and fingerCurl arrays in negative and positive local X order. Curl adds to the default grip. To plant feet, set plant=true and pass both ankles in local coordinates before height scaling. Check hand contact and foot placement visually.

## Depth references

For a depth map from an actor scene, use the same editable source, clock, aspect and camera. Render directly from the depth buffer. Keep color as the default for ordinary visual previews. For new scenes, put temporary overlays and effect geometry inside `if(!depthPass){...}` in stage() so underlying surfaces remain visible. Keep movement shared. The bundled Bentley omits its temporary flash automatically.

```bash
# Same nominal eight-second shot, 192 frames, 1080p depth only
bash "$ROOT/scripts/render.sh" take01.cpp depth01.mp4 8 hd 0 depth
# Test shot two alone with a custom range in scene units
bash "$ROOT/scripts/render.sh" take01.cpp range02.mp4 4 draft 96 depth 0.8 40
```

Use `depthRange(nearZ,farZ)` in camera() for each setup, with 0.05 <= nearZ < farZ. The defaults are 0.5 and 50. Optional final arguments override both for the whole clip. Keep the range fixed across each continuous shot. Put the near value just closer than the nearest important surface and the far value beyond the background action. Lower nearZ if the foreground clips white. Raise nearZ if faces lack contrast and nothing is clipped. Increase farZ if the background disappears.

Check near-white foreground, dark distant objects, black sky, steady levels, natural occlusion and the same cut frames as the color preview. The silent H.264 output encodes relative camera-space depth using a nonlinear grayscale curve. It is a visual guide, unsuitable for metric measurements. A rendered MP4 alone lacks the underlying geometry.

If a later generation is requested, use the depth MP4 alone for blocking, camera and timing, with separate photographic stills for appearance. Explain that lighter means closer. Exclude the color preview unless requested. Check the target model's reference options. Do not promise complete style separation.

## Renderer conventions

- assets/previs.hpp supplies vector V, transforms T, geometry, lighting, depth buffering and frame output. Use t in seconds and frame starting at zero. Geometry resets every frame. Use ease(start,end) for a smooth 0 to 1 curve and mix(a,b,fraction) for positions.
- Set obj to a transform for local geometry, compose parent * yaw(position,radians), and restore the parent. Use X, Y, Z axes, Z up. Use box(center,fullSize,color), oval(center,radii,color), rod(from,to,radius,color), tube(from,to,radiusA,radiusB,color), rim(center,axis,radius,thickness,color) with 0xRRGGBB colors.
- Set look(eye,target,lens) each frame. Lens is focal length divided by frame width. Increase it to tighten framing. Move the eye around a fixed target to change angle. Place camera cuts at exact frame boundaries.
- Render with bash scripts/render.sh SCENE.cpp NEW.mov|NEW.mp4 SECONDS draft|hd|4k [START_FRAME] [color|depth] [NEAR FAR]. Use draft for 960x540 checks, hd for 1920x1080 output and 4k for 3840x2160. To inspect just shot two of the Bentley, pass 4 draft 96. START_FRAME retains the original animation clock. Use unique filenames.

Check frames on both sides of cuts and through key actions for occlusion, clipping, direction, seat positions and empty scenery. Verify duration and show the requested preview. Only send to a generation service if requested. When submitting a photorealistic shot, assign the animatic to blocking, camera framing and timing only, with the stills supplying appearance. Keep the preview out of start and end frame slots unless specifically directed.
