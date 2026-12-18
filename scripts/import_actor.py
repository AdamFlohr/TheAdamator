"""Bake a local character into a reusable Adamator motion cache. Input is never modified."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def arguments(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path, help='New .act file, or .json when inspecting')
    p.add_argument('--inspect', action='store_true', help='Report meshes, bone names, actions and materials only')
    p.add_argument('--frames', type=int, default=1)
    p.add_argument('--start', type=int, help='Source frame, defaults to first available action key or 0')
    p.add_argument('--height', type=float, help='Set standing height in meters using the rest bounds')
    p.add_argument('--action', help='Play a named imported armature action')
    p.add_argument('--pose', type=Path, help='Local XYZ Euler degrees keyed by output frame and bone')
    p.add_argument('--rest', action='store_true', help='Clear imported motion before posing')
    p.add_argument('--allow-missing', action='store_true', help='Permit fallback colors for missing textures')
    a = p.parse_args(argv)
    if a.source.suffix.lower() not in ('.glb', '.gltf', '.fbx') or not a.source.is_file():
        p.error('Choose an existing GLB, glTF or binary FBX file')
    if a.output.suffix.lower() != ('.json' if a.inspect else '.act'):
        p.error('Use a new .json for inspection or .act for animation')
    if a.output.exists() or (not a.inspect and a.output.with_suffix('.json').exists()):
        p.error('Choose a fresh output stem to keep earlier takes')
    if not 1 <= a.frames <= 24000 or a.height is not None and not 0 < a.height < 100:
        p.error('Invalid frame count or height')
    if a.rest and a.action:
        p.error('Choose --rest or --action')
    return a


def run(a):
    import bpy
    import numpy as np
    from mathutils import Euler, Vector, Matrix
    import struct
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    if a.source.suffix.lower() == '.fbx':
        result = bpy.ops.import_scene.fbx(filepath=str(a.source.resolve()), use_image_search=False,
                                          use_anim=True, anim_offset=0.0)
    else:
        result = bpy.ops.import_scene.gltf(filepath=str(a.source.resolve()))
    if 'FINISHED' not in result:
        raise ValueError('Character import failed')
    # Blender FBX may change the scene clock. Its keys use integer fps.
    source_fps = scene.render.fps
    objects = sorted(scene.objects, key=lambda o:o.name)
    rigs = [o for o in objects if o.type == 'ARMATURE']
    controls = {bone.custom_shape for rig in rigs for bone in rig.pose.bones if bone.custom_shape}
    meshes = [o for o in objects if o.type == 'MESH' and len(o.data.polygons)
              and not o.hide_render and o not in controls and o.visible_get()]
    if not meshes:
        raise ValueError('No triangle geometry found')
    actions = {ac.name:list(ac.frame_range) for ac in bpy.data.actions}
    warnings = []
    if a.rest or a.action:
        for ob in (objects if a.rest else rigs):
            ob.animation_data_clear()
            if ob.type == 'ARMATURE':
                for bone in ob.pose.bones:
                    bone.matrix_basis = Matrix.Identity(4)
    if a.action:
        if len(rigs) != 1 or a.action not in actions:
            raise ValueError('Named playback requires one rig and an action listed in --inspect')
        rigs[0].animation_data_create().action = bpy.data.actions[a.action]
    starts = [ob.animation_data.action.frame_range[0] for ob in objects
              if ob.animation_data and ob.animation_data.action]
    first = a.start if a.start is not None else round(min(starts, default=0))
    scene.frame_set(first)
    # Anchor once. Per-frame normalization would erase root motion and foot lifts.
    for ob in rigs:
        ob.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    points = np.array([tuple(ob.matrix_world @ Vector(corner))
                       for ob in meshes for corner in ob.bound_box])
    lo, hi = points.min(0), points.max(0)
    center = (lo + hi) / 2
    center[2] = lo[2]
    scale = (a.height / max(1e-8, hi[2] - lo[2])) if a.height else 1
    for ob in rigs:
        ob.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
    keys = {}
    if a.pose:
        if len(rigs) != 1:
            raise ValueError('A pose track requires exactly one imported skeleton')
        for frame, entries in json.loads(a.pose.read_text()).items():
            for name, xyz in entries.items():
                if name not in rigs[0].pose.bones:
                    raise ValueError('Unknown bone: ' + name)
                rot = Euler(tuple(np.radians(xyz)), 'XYZ').to_quaternion()
                keys.setdefault(name, []).append((int(frame), rot))
        for track in keys.values():
            track.sort(key=lambda v:v[0])
    def pose(frame):
        source = first + frame * (source_fps * 1001 / 24000)
        whole = int(np.floor(source))
        scene.frame_set(whole, subframe=source - whole)
        for name, track in keys.items():
            bone = rigs[0].pose.bones[name]
            left = next((k for k in reversed(track) if k[0] <= frame), track[0])
            right = next((k for k in track if k[0] >= frame), track[-1])
            u = (frame - left[0]) / max(1, right[0] - left[0])
            u = min(1., max(0., u))
            rotation = left[1].slerp(right[1], u*u*(3-2*u))
            bone.rotation_mode = 'QUATERNION'
            bone.rotation_quaternion = rotation
        bpy.context.view_layer.update()
    def image_node(socket, seen):
        for link in socket.links:
            node = link.from_node
            if node in seen:
                continue
            seen.add(node)
            if node.type == 'TEX_IMAGE':
                return node
            for inp in node.inputs:
                result = image_node(inp, seen)
                if result:
                    return result
    slots, textures, materials = {}, {}, []
    def material(mat):
        if mat in slots:
            return slots[mat]
        base = [.49, .49, .49, 1.0] if not mat else list(mat.diffuse_color)
        rough, metallic, bitmap, alpha = .54, 0., None, False
        if mat and mat.use_nodes:
            bs = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if bs:
                socket = bs.inputs['Base Color']
                base = list(socket.default_value)
                rough = bs.inputs['Roughness'].default_value
                metallic = bs.inputs['Metallic'].default_value
                tex = image_node(socket, set())
                alpha = bool(bs.inputs['Alpha'].is_linked)
                if tex:
                    bitmap = tex.image
                    base = [1.,1.,1.,1.]
                    if not bitmap or not all(bitmap.size):
                        warnings.append('Missing image for ' + mat.name)
                        bitmap = None
                        base = [.5,.5,.5,1.]
                    else:
                        textures.setdefault(bitmap,len(textures))
                elif socket.is_linked:
                    warnings.append('Unsupported base color network on ' + mat.name)
        info = dict(material=mat.name if mat else 'Default', color=base[:3], texture=textures.get(bitmap,-1),
                    roughness=rough, metallic=metallic, cutout=alpha)
        slots[mat] = len(materials)
        materials.append(info)
        return slots[mat]
    maps = {}
    for ob in meshes:
        maps[ob] = np.asarray([material(m.material) for m in ob.material_slots] or [material(None)], '<u4')
        if not ob.data.uv_layers and any(materials[i]['texture'] >= 0 for i in maps[ob]):
            warnings.append('Missing UVs for ' + ob.name)
    report = dict(source=a.source.name, fps='24000/1001', source_fps=source_fps, frames=a.frames, first=first,
        meshes={o.name:dict(vertices=len(o.data.vertices),groups=len(o.vertex_groups),
                  skins=[m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object])
                for o in meshes},
        rigs={o.name:[b.name for b in o.pose.bones] for o in rigs}, actions=actions,
        textures=[dict(name=im.name,size=list(im.size)) for im in textures],
        materials=materials, warnings=warnings, size_m=((hi-lo)*scale).tolist())
    if a.inspect:
        with a.output.open('x') as f:
            json.dump(report, f, indent=2)
        return
    if warnings and not a.allow_missing:
        raise ValueError('; '.join(warnings) + '. Fix the files or explicitly choose --allow-missing.')
    def array(collection, field, n, dtype='<f4'):
        buf = np.empty(len(collection)*n, dtype=dtype)
        collection.foreach_get(field, buf)
        return buf.reshape((-1,n))
    def srgb(x):
        return np.where(x <= .0031308, x*12.92, 1.055*np.maximum(0,x)**(1/2.4)-.055)
    pose(0)
    graph = bpy.context.evaluated_depsgraph_get()
    counts = [len(o.evaluated_get(graph).data.vertices) for o in meshes]
    indices, uvs, attrs = [], [], []
    offset = 0
    for ob, count in zip(meshes,counts):
        mesh = ob.evaluated_get(graph).data
        mesh.calc_loop_triangles()
        tri = mesh.loop_triangles
        vi = array(tri,'vertices',3,'<i4')
        indices.append(vi + offset)
        loops = array(tri,'loops',3,'<i4')
        uv = mesh.uv_layers.active
        uvs.append(array(uv.data,'uv',2)[loops] if uv else np.zeros((len(tri),3,2)))
        mi = array(tri,'material_index',1,'<i4').ravel()
        attrs.append(maps[ob][np.minimum(mi,len(maps[ob])-1)])
        offset += count
    report['triangles'] = sum(map(len,indices))
    if offset > 5000000 or report['triangles'] > 8000000:
        raise ValueError('Simplify the source mesh first')
    estimate = 24*offset*a.frames + 40*report['triangles'] + sum(4*im.size[0]*im.size[1] for im in textures)
    report['estimated_bytes'] = estimate
    if estimate + 33554432 > shutil.disk_usage(a.output.parent).free:
        raise ValueError('Insufficient space. Bake fewer frames.')
    with tempfile.TemporaryDirectory(dir=a.output.parent) as td:
        cache = Path(td)/'take'
        with cache.open('wb') as out:
            out.write(struct.pack('<8s5I',b'ADACT001',offset,report['triangles'],len(materials),len(textures),a.frames))
            for im in textures:
                w,h = im.size
                if w*h > 16777216:
                    raise ValueError('Reduce texture size to 4096 squared or smaller')
                px = np.empty(w*h*4, '<f4')
                im.pixels.foreach_get(px)
                px = px.reshape((-1,4))
                # Blender exposes sRGB byte textures in their encoded space.
                if im.is_float or im.colorspace_settings.name in ('Linear', 'Linear Rec.709'):
                    px[:,:3] = srgb(px[:,:3])
                out.write(struct.pack('<II',w,h))
                (np.clip(px,0,1)*255+.5).astype('u1').tofile(out)
            for mat in materials:
                out.write(struct.pack('<i5fI',mat['texture'],*srgb(np.array(mat['color'])),
                                      mat['roughness'],mat['metallic'],mat['cutout']))
            np.concatenate(indices).astype('<u4').tofile(out)
            np.concatenate(uvs).astype('<f4').tofile(out)
            np.concatenate(attrs).astype('<u4').tofile(out)
            for i in range(a.frames):
                pose(i)
                for ob,n in zip(meshes,counts):
                    ev = ob.evaluated_get(graph)
                    verts = ev.data.vertices
                    if len(verts)!=n:
                        raise ValueError('Changing mesh topology on '+ob.name)
                    M = np.array(ev.matrix_world)
                    v = (array(verts,'co',3) @ M[:3,:3].T + M[:3,3] - center)*scale
                    norm = array(verts,'normal',3) @ np.linalg.pinv(M[:3,:3])
                    norm /= np.maximum(1e-10, np.linalg.norm(norm,axis=1,keepdims=True))
                    if not np.isfinite(v).all() or not np.isfinite(norm).all():
                        raise ValueError('Invalid vertex data')
                    np.hstack((v,norm)).astype('<f4').tofile(out)
        meta=Path(td)/'metadata'
        meta.write_text(json.dumps(report,indent=2))
        os.link(cache,a.output)
        os.link(meta,a.output.with_suffix('.json'))


if __name__ == '__main__':
    if 'bpy' in sys.modules and '--' in sys.argv:
        run(arguments(sys.argv[sys.argv.index('--')+1:]))
    else:
        arguments(sys.argv[1:])
        exe = os.getenv('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
        if not shutil.which(exe):
            raise SystemExit('Set BLENDER to a Blender executable with glTF and FBX importers.')
        env = dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
        subprocess.run([exe,'-b','--factory-startup','--disable-autoexec','-t','4','--python-exit-code','1',
                        '--python',str(Path(__file__).resolve()),'--',*sys.argv[1:]],check=True,env=env)
