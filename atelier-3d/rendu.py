import bpy, math, time
def reset(engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    w=bpy.data.worlds.new('monde'); s.world=w; w.use_nodes=True
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='PNG'; s.render.use_persistent_data=True
    return s
def cam(loc,target,lens=35,fstop=None,focus=None,shift=(0,0)):
    from mathutils import Vector
    d=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',d); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); d.lens=lens; d.sensor_width=36; d.shift_x,d.shift_y=shift; d.clip_end=900
    if fstop: d.dof.use_dof=True; d.dof.aperture_fstop=fstop; d.dof.focus_distance=focus
    bpy.context.scene.camera=o; return o
def area(loc,target,size,power,color=(1,1,1)):
    from mathutils import Vector
    l=bpy.data.lights.new('zone','AREA'); l.size=size; l.energy=power; l.color=color; o=bpy.data.objects.new('zone',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def render(path,w,h,spp,border=None,alpha=False,mode='RGBA'):
    s=bpy.context.scene; r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; s.cycles.samples=spp; r.film_transparent=alpha; r.filepath=path; r.image_settings.color_mode=mode
    r.use_border=bool(border); r.use_crop_to_border=bool(border)
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border
    t=time.time(); bpy.ops.render.render(write_still=True); print('RENDU',path,round(time.time()-t,1),'s',flush=True)
