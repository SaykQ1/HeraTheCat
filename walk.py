"""Build the four-beat walk from the packed portrait scene. Blender 4.5."""
import bpy as b
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
root=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(root/'HeraTheCat.blend'))
s=b.context.scene
s.frame_set(1)
head=s.objects['Neck']
head.animation_data_clear()
guard=s.objects['Body'].data.materials[1]
for name in ['Body','Tail']:
    b.data.objects.remove(s.objects[name],do_unlink=True)
s.frame_end=24
s.render.fps=24
s.cycles.samples=9
s.render.resolution_x=360
s.render.resolution_y=200
s.camera.location=(12,.1,2.22)
s.camera.rotation_euler=(pi/2,0,pi/2)
s.camera.data.ortho_scale=8.68
s.objects['Area'].location=(4,-4,7)
s.objects['Area'].rotation_euler=(Vector((0,0,2))-s.objects['Area'].location).to_track_quat('-Z','Y').to_euler()
s.objects['Area'].data.energy=350
head.scale=(.78,)*3
def segment(name,radii,shade=.74,count=500,taper=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=22)
    o=b.context.object
    o.name=name
    for v in o.data.vertices:
        for i,r in enumerate(radii):
            v.co[i]*=r*(1+taper*v.co.z if i!=2 else 1)
    for p in o.data.polygons:p.use_smooth=True
    mat=b.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    shader=nodes.get('Principled BSDF')
    coord=nodes.new('ShaderNodeTexCoord')
    xyz=nodes.new('ShaderNodeSeparateXYZ')
    link(coord.outputs['Generated'],xyz.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.25
    ramp.color_ramp.elements[0].color=(shade,shade*.98,shade*.95,1)
    ramp.color_ramp.elements[1].color=(shade*.47,shade*.46,shade*.46,1)
    link(xyz.outputs['Z'],ramp.inputs[0])
    for slot in ['Base Color','Emission Color']:link(ramp.outputs[0],shader.inputs[slot])
    shader.inputs['Emission Strength'].default_value=.46
    o.data.materials.append(mat)
    o.data.materials.append(guard)
    b.ops.object.particle_system_add()
    ps=o.particle_systems[0].settings
    ps.type='HAIR'
    ps.material=2
    ps.count=count
    ps.hair_length=.104 if count>900 else .064
    ps.child_type='INTERPOLATED'
    ps.rendered_child_count=7
    ps.child_percent=2
    ps.radius_scale=.003
    ps.root_radius=.48
    ps.tip_radius=.05
    ps.roughness_1=.011
    ps.clump_factor=.15
    ps.length_random=.3
    return o
trunk=segment('Spine',(.84,2.06,.94),.76,10600)
bib=segment('Ruff',(.77,.86,.97),.86,3800)
legs=[]
for side in [-1,1]:
    for front in [True,False]:
        label=('Fore' if front else 'Hind')+(' near' if side==1 else ' far')
        legs.append((side,front,
          segment(label+' upper',(.37,.43 if front else .56,.70),.72,1550,-.26),
          segment(label+' lower',(.246,.25,.5),.83,650,-.13),
          segment(label+' ankle',(.198,.20,.35),.85),
          segment(label+' paw',(.232,.315,.168),.92)))
tail=[segment('Tail %02d'%i,(.216,.216,.26),.34+.12*cos(i*1.1),180) for i in range(22)]
def key(o,xyz,rotation=(0,0,0)):
    o.location=xyz
    o.rotation_euler=rotation
    for prop in ['location','rotation_euler']:o.keyframe_insert(data_path=prop,frame=f)
def bone(o,p,q,length):
    delta=q-p
    key(o,(p+q)*.5,delta.to_track_quat('Z','Y').to_euler())
    o.scale.z=(delta.length+.33)/length
    o.keyframe_insert(data_path='scale',frame=f)
for f in range(1,26):
    t=(f-1)/24
    a=2*pi*t
    bob=.054*cos(2*a)
    key(trunk,(.06*sin(a),0,2.04+bob),(.036*sin(2*a),0,.04*cos(a)))
    key(bib,(0,-1.17,2.17+bob))
    key(head,(0,-1.91,2.44+.07*cos(2*a-.6)),(-.052+.034*sin(2*a),.027*cos(a),.78+.12*sin(a)))
    for side,front,upper,lower,ankle,paw in legs:
        u=(t+(.5 if side<0 else 0)+(.0 if front else .21))%1
        swing=max(0,(u-.62)/.38)
        offset=2.42*(min(.62,u)-.31)-1.5004*(.5-.5*cos(pi*swing))
        lift=.32*sin(pi*swing)**2
        y=-1.19 if front else 1.19
        x=side*.49
        hip=Vector((x,y+.10*sin(2*pi*u),2.27+bob))
        foot=Vector((x,y+offset,.16+lift))
        wrist=foot+Vector((0,.14 if front else .32,.40+.12*lift))
        knee=hip.lerp(wrist,.52)+Vector((0,.21 if front else -.35,.02))
        bone(upper,hip,knee,1.4)
        bone(lower,knee,wrist,1)
        bone(ankle,wrist,foot,.7)
        key(paw,foot,(.22*sin(2*pi*swing),0,0))
    for i,o in enumerate(tail):
        u=i/21
        key(o,(.28*u*sin(a-u),1.61+1.66*sin(u*2.12)+.16*u*sin(a-u),2.29+1.71*u+.13*u*cos(a-2*u)))
s.frame_set(1)
s.render.filepath='//frames/walk'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'HeraWalk.blend'),compress=True)
b.ops.render.render(animation=True)

