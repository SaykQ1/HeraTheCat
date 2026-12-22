import bpy as b, math, os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.use_denoising=True
s.cycles.max_bounces=2
s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=384
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.render.fps=18
s.frame_end=13
im=b.data.images.load(str(root/'hera.png'))
im.pack()
m=b.data.materials.new('Silver chinchilla • front projection')
m.use_nodes=True
n=m.node_tree.nodes
link=m.node_tree.links.new
tex=n.new('ShaderNodeTexImage')
tex.image=im
bs=n.get('Principled BSDF')
mix=n.new('ShaderNodeMixRGB')
attr=n.new('ShaderNodeAttribute')
attr.attribute_name='Mantle'
link(attr.outputs['Alpha'],mix.inputs[0])
link(tex.outputs[0],mix.inputs[1])
grain=n.new('ShaderNodeTexNoise')
grain.inputs['Scale'].default_value=145
grain.inputs['Detail'].default_value=3
patch=n.new('ShaderNodeTexNoise')
patch.inputs['Scale'].default_value=6
patch.inputs['Detail'].default_value=4
for node,amount in [(grain,.74),(patch,.36)]:
    mod=n.new('ShaderNodeMixRGB')
    mod.blend_type='OVERLAY'
    mod.inputs[0].default_value=amount
    link(attr.outputs['Color'] if node==grain else previous,mod.inputs[1])
    link(node.outputs[0],mod.inputs[2])
    previous=mod.outputs[0]
link(previous,mix.inputs[2])
link(mix.outputs[0],bs.inputs['Base Color'])
link(mix.outputs[0],bs.inputs['Emission Color'])
bs.inputs['Emission Strength'].default_value=.58
bs.inputs['Roughness'].default_value=.65
def point(x,y,d):
    return Vector(((x-313.5)/100,d/100,(313.5-y)/100))
def paint(o):
    o.data.materials.append(m)
    uv=o.data.uv_layers.active or o.data.uv_layers.new()
    b.context.view_layer.update()
    for l in o.data.loops:
        v=o.matrix_world @ o.data.vertices[l.vertex_index].co
        uv.data[l.index].uv=((313.5+100*v.x)/1254,1-(313.5-100*v.z)/1254)
    for p in o.data.polygons:p.use_smooth=True
    col=o.data.color_attributes.get('Mantle') or o.data.color_attributes.new(name='Mantle',type='FLOAT_COLOR',domain='POINT')
    for v in o.data.vertices:
        pos=o.matrix_world @ v.co
        a=min(1,max(0,(v.co.y+.59)*2.4))
        if o.name.startswith('Tail'):a=1
        shade=.70-.35*min(1,max(0,(pos.y+.4)*.55+pos.z*.22))
        if o.name.startswith('Tail'):shade=.31+.14*math.cos(pos.x*21+pos.y*6)
        col.data[v.index].color=(shade,shade*.97,shade*.96,a)
def pivot(name,x,y,d):
    a=b.data.objects.new(name,None)
    s.collection.objects.link(a)
    a.location=point(x,y,d)
    a.empty_display_size=.2
    return a
head=pivot('Neck',314,260,-65)
def attach(o,a):
    o.parent=a
    o.matrix_parent_inverse=a.matrix_world.inverted()
def oval(name,x,y,d,w,h,r,parent=None,angle=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,location=point(x,y,d))
    o=b.context.object
    o.name=name
    o.scale=(w/100,r/100,h/100)
    o.rotation_euler.y=angle
    paint(o)
    if parent:attach(o,parent)
    return o
oval('Torso',324,367,40,148,193,166)
oval('Bib',308,332,-42,130,138,103)
for i in [-1,1]:
    oval('Haunch',324+i*104,466,58,76,113,105,angle=-i*.19)
    oval('Hock',318+i*93,565,14,39,25,65)
    oval('Foreleg',313+i*58,472,-77,45,126,47,angle=i*.15)
    oval('Mitten',313+i*39,581,-99,41,25,57)
    for j in [-1,0,1]:oval('Toe',313+i*39+j*20,590,-140,15,15,17)
oval("Belly",311,487,24,87,83,90)
for k in range(21):
    t=k/20
    oval('Tail base',465-137*t*t,500+65*math.sin(t*math.pi)-108*t**4,30+185*t,36,35,36)
for j in range(24):
    t=j/23
    oval('Tail',465+23*math.sin(t*math.pi)-60*t*t,500+66*math.sin(t*1.65),30-125*t,37,36,38)
silk=b.data.materials.new('Silk')
silk.use_nodes=True
silk.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.8
oval('Cranium',313,176,-73,149,126,114,head)
oval('Chin',323,260,-158,42,25,24,head)
for i in [-1,1]:
    oval('Muzzle',324+i*26,246,-172,36,26,27,head)
    def jewel(label,x,y,d,w,h,r,rgb):
        o=oval(label,x,y,d,w,h,r,head)
        mat=b.data.materials.new(label)
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=(*rgb,1)
        shader.inputs['Roughness'].default_value=.19
        shader.inputs['Emission Color'].default_value=(*rgb,1)
        shader.inputs['Emission Strength'].default_value=.44
        mat.diffuse_color=(*rgb,1)
        o.data.materials.clear()
        o.data.materials.append(mat)
        return o
    x=322+i*53
    jewel('Limbal ring',x,191,-178,23,18,16,(.014,.009,.006))
    jewel('Hazel iris',x+i,191,-184,19,16,12,(.145,.119,.066))
    jewel('Pupil',x+i*4,190,-192,12,13,6,(.004,.006,.009))
    jewel('Catchlight',x+i*4-4,184,-198,1.45,1.45,1,(1,1,1))
    ear=oval('Pinna',312+i*103,96,-83,54,82,32,None,i*.68)
    for v in ear.data.vertices:
        v.co.x*=1-.56*v.co.z
        if v.co.y<0:v.co.y*=.43+.57*v.co.x**2
    paint(ear)
    attach(ear,head)
    for j in range(6):
        c=b.data.curves.new('Vibrissa','CURVE')
        c.dimensions='3D'
        c.bevel_depth=.002
        c.materials.append(silk)
        sp=c.splines.new('BEZIER')
        sp.bezier_points.add(2)
        for k,p in enumerate(sp.bezier_points):
            p.co=point(324+i*(31+k*60),243+j*2+k*k*(j*2.7-4),-199-k*9)
            p.handle_left_type=p.handle_right_type='AUTO'
            p.radius=1-.4*k
        obj=b.data.objects.new('Whisker',c)
        s.collection.objects.link(obj)
        attach(obj,head)
nose=jewel('Rose leather',324,239,-198,14,9,8,(.26,.096,.072))
for v in nose.data.vertices:v.co.x*=1+.59*v.co.z
for i in [-1,1]:jewel('Nostril',324+8*i,238,-205,3,1.6,1.2,(.025,.008,.005))
def fuse(parts,name,parent):
    b.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    b.ops.object.join()
    o=parts[0]
    o.name=name
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    o.data.remesh_voxel_size=.042
    b.ops.object.voxel_remesh()
    smooth=o.modifiers.new('Soft transitions','SMOOTH')
    smooth.iterations=7
    smooth.factor=.75
    b.ops.object.modifier_apply(modifier=smooth.name)
    o.data.materials.clear()
    paint(o)
    for v in o.data.vertices:
        pos=o.matrix_world @ v.co
        shade=.73-.40*min(1,max(0,(pos.y+.3)*.67+pos.z*.19))
        a=min(1,max(0,(pos.y+(1.43 if parent else .74))*1.8))
        if name=='Tail':
            a=1
            shade=.31+.085*math.cos(pos.x*16+pos.y*6)
        o.data.color_attributes['Mantle'].data[v.index].color=(shade,shade*.98,shade,a)
    b.ops.object.particle_system_add()
    ps=o.particle_systems[-1].settings
    ps.type='HAIR'
    fur=b.data.materials.new('Guard hair')
    fur.use_nodes=True
    coat=fur.node_tree.nodes.get('Principled BSDF')
    color=(.46,.448,.43,1) if name!='Tail' else (.26,.25,.24,1)
    coat.inputs['Base Color'].default_value=color
    coat.inputs['Emission Color'].default_value=color
    coat.inputs['Emission Strength'].default_value=.62
    o.data.materials.append(fur)
    strand=fur.node_tree.nodes.new('ShaderNodeHairInfo')
    ramp=fur.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.71,.68,.65,1)
    ramp.color_ramp.elements[1].color=(.23,.225,.22,1) if name!='Tail' else (.09,.09,.09,1)
    fur.node_tree.links.new(strand.outputs['Intercept'],ramp.inputs[0])
    for socket in ['Base Color','Emission Color']:
        fur.node_tree.links.new(ramp.outputs[0],coat.inputs[socket])
    ps.material=2
    ps.count=22000 if name!='Tail' else 5100
    ps.hair_length=.084 if parent else .136
    ps.hair_step=2
    ps.child_type='INTERPOLATED'
    ps.rendered_child_count=9
    ps.child_percent=2
    ps.roughness_1=.016
    ps.clump_factor=.18
    ps.length_random=.32
    ps.root_radius=.36
    ps.tip_radius=.04
    ps.radius_scale=.004
    ps.display_percentage=25
    if parent:
        mask=o.vertex_groups.new(name='Short facial hair')
        for v in o.data.vertices:
            p=o.matrix_world @ v.co
            mask.add([v.index],min(1,max(.08,(p.y+1.78)*2.5)),'REPLACE')
        o.particle_systems[-1].vertex_group_length=mask.name
for names,label,parent in [(('Torso','Haunch','Foreleg','Mitten','Toe','Belly','Hock','Bib'),'Body',None),(('Cranium','Chin','Muzzle'),'Face',head),(('Tail',),'Tail',None)]:
    fuse([o for o in s.objects if o.name.startswith(names)],label,parent)
for f in range(1,14):
    t=(f-1)/12
    head.rotation_euler=(.04*t,.19*t,-.12*t)
    head.keyframe_insert(data_path='rotation_euler',frame=f)
b.ops.object.camera_add(location=(0,-12,0),rotation=(math.pi/2,0,0))
s.camera=b.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=6.27
b.ops.object.light_add(type='AREA',location=(-3,-6,5))
light=b.context.object
light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
light.data.energy=250
light.data.shape='DISK'
light.data.size=5
s.render.filepath='//frames/'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'HeraTheCat.blend'),compress=True)
for f in range(1,49):
    s.frame_set(f if f<=13 else 1)
    angle=0 if f<=13 else (f-13)*math.pi/18
    s.camera.location=(12*math.sin(angle),-12*math.cos(angle),0)
    s.camera.rotation_euler.z=angle
    s.render.filepath=str(root/'frames'/f'{f:04}.png')
    b.ops.render.render(write_still=True)






