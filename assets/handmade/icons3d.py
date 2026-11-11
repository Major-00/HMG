# Builds the Index book and the Shop cart as small 3D models and renders each as a glossy icon
# with a thick navy outline, to sit beside the wing, gear and stat icons.
import bpy, math, numpy as np, sys
from mathutils import Vector
OUT="/Users/majorm/HMG/assets/handmade/"
WHICH=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["book","cart"]
RES=640

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.samples=96; sc.cycles.use_denoising=True
    sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=RES
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
    w.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.45
    return sc
def mat(name,rgb,rough=0.33,metal=0.0,coat=0.35):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value=(*[c**2.2 for c in rgb],1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    for k in ("Coat Weight","Clearcoat"):
        if k in b.inputs: b.inputs[k].default_value=coat
    return m
def box(name,c,s,m,bev=0.05,seg=5,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.name=name; o.scale=s
    bpy.ops.object.transform_apply(scale=True)
    if bev>0:
        md=o.modifiers.new("b","BEVEL"); md.width=bev; md.segments=seg; md.limit_method='ANGLE'
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=parent; return o
def light(loc,energy,size):
    d=bpy.data.lights.new("l","AREA"); d.energy=energy; d.size=size
    o=bpy.data.objects.new("l",d); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(sc,scale,elev=14):
    d=bpy.data.cameras.new("c"); d.type='ORTHO'; d.ortho_scale=scale
    o=bpy.data.objects.new("c",d); bpy.context.collection.objects.link(o)
    e=math.radians(elev); o.location=(0,-10*math.cos(e),10*math.sin(e))
    o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
def lights():
    light((-5,-6,7),1500,2.5); light((6,-5,0),200,8); light((0,3,8),400,6)
def finish(sc,name):
    sc.render.filepath=OUT+"_raw_"+name+".png"; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(sc.render.filepath); img.colorspace_settings.name="Non-Color"; n=RES
    a=np.empty(n*n*4,np.float32); img.pixels.foreach_get(a); a=a.reshape(n,n,4)
    al=a[:,:,3]; r=int(n*0.030); big=np.zeros_like(al)
    pad=np.pad(al,r)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            d=math.hypot(dx,dy)
            if d<=r+0.5:
                k=min(1.0,r+0.5-d)
                big=np.maximum(big,k*pad[r+dy:r+dy+n,r+dx:r+dx+n])
    ink=np.array([0.04,0.06,0.19],np.float32)
    rgb=a[:,:,:3]*al[:,:,None]+ink*(1-al[:,:,None])   # straight colour over ink
    r2=r+max(2,int(n*0.006)); rim=np.zeros_like(al); pad2=np.pad(al,r2)
    for dy in range(-r2,r2+1):
        for dx in range(-r2,r2+1):
            d=math.hypot(dx,dy)
            if d<=r2+0.5: rim=np.maximum(rim,min(1.0,r2+0.5-d)*pad2[r2+dy:r2+dy+n,r2+dx:r2+dx+n])
    big=np.clip(big,0,1)[:,:,None]; glow=np.array([0.10,0.28,0.62],np.float32)
    rgb=rgb*big+glow*(1-big)
    out=np.dstack([rgb,np.clip(np.maximum(big[:,:,0],rim*0.75),0,1)])
    m=out[:,:,3]>0.02; ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    c=out[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1].copy(); h,w=c.shape[:2]
    k=min(1.0,260/max(w,h)); ni=bpy.data.images.new(name,w,h,alpha=True); ni.alpha_mode='STRAIGHT'
    ni.pixels.foreach_set(c.ravel()); ni.scale(max(1,round(w*k)),max(1,round(h*k)))
    ni.filepath_raw=OUT+name+".png"; ni.file_format='PNG'; ni.save(); print("SAVED",name,ni.size[:])

def book():
    sc=reset(); root=bpy.data.objects.new("root",None); bpy.context.collection.objects.link(root)
    blue=mat("blue",(0.05,0.50,1.0)); deep=mat("deep",(0.03,0.30,0.88)); page=mat("page",(1.0,0.93,0.80),0.6,0,0); gold=mat("gold",(1.0,0.74,0.08))
    box("back",(0,0.33,0),(1.56,0.14,2.06),deep,0.068,6,parent=root)
    box("pages",(-0.02,0,0),(1.40,0.56,1.88),page,0.04,parent=root)
    box("front",(0,-0.33,0),(1.56,0.14,2.06),blue,0.068,6,parent=root)
    box("spine",(-0.74,0,0),(0.26,0.80,2.06),blue,0.125,8,parent=root)
    box("hinge",(-0.50,-0.385,0),(0.07,0.05,1.96),deep,0.022,parent=root)
    # ribbon bookmark with a notched end, hanging out of the bottom
    v=[(-0.17,0,0.0),(0.17,0,0.0),(0.17,0,-0.62),(0,0,-0.45),(-0.17,0,-0.62)]
    me=bpy.data.meshes.new("rib"); me.from_pydata(v,[],[(0,1,2,3,4)]); o=bpy.data.objects.new("rib",me); bpy.context.collection.objects.link(o)
    s=o.modifiers.new("s","SOLIDIFY"); s.thickness=0.09; s.offset=0
    b=o.modifiers.new("b","BEVEL"); b.width=0.02; b.segments=3
    o.location=(-0.18,-0.02,-0.84); o.data.materials.append(gold); o.parent=root
    root.rotation_euler=(math.radians(-30),math.radians(-14),math.radians(-34))
    camera(sc,3.5,6); lights(); finish(sc,"i_index_h")

def tube(pts,r,m,parent,cyclic=False):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyclic
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); o.parent=parent
    for q in pts:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r*1.0,location=q,segments=20,ring_count=10); s=bpy.context.object
        bpy.ops.object.shade_smooth(); s.data.materials.append(m); s.parent=parent
    return o
def cart():
    sc=reset(); root=bpy.data.objects.new("root",None); bpy.context.collection.objects.link(root)
    red=mat("red",(1.0,0.14,0.15)); dark=mat("dark",(0.07,0.08,0.12),0.35); silver=mat("silver",(0.85,0.87,0.92),0.2,1.0)
    R=0.125; Y=0.34
    TF,TB=(-1.05,1.0),(0.85,1.0); BF,BB=(-0.72,0.12),(0.62,0.12)
    def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    for y in (-Y,Y):
        P=lambda p:(p[0],y,p[1])
        tube([P(TF),P(TB),P(BB),P(BF)],R,red,root,True)                     # side frame
        if y<0:
            tube([P(lerp(TF,BF,.5)),P(lerp(TB,BB,.5))],R*.8,red,root)           # mid bar
            for t in (1/3,2/3): tube([P(lerp(TF,TB,t)),P(lerp(BF,BB,t))],R*.8,red,root)
        tube([P(BB),P((0.70,-0.22)),P((-0.80,-0.22))],R,red,root)           # chassis
        tube([P(TB),P((1.02,1.46))],R*1.15,red,root)                        # handle post
        for x in (-0.52,0.42):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.29,depth=0.22,location=(x,y,-0.52),rotation=(math.radians(90),0,0),vertices=40); w=bpy.context.object
            md=w.modifiers.new("b","BEVEL"); md.width=0.08; md.segments=6; bpy.ops.object.shade_smooth(); w.data.materials.append(dark); w.parent=root
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13,location=(x,y+(-0.10 if y<0 else 0.10),-0.52)); h=bpy.context.object
            h.scale=(1,0.5,1); bpy.ops.object.shade_smooth(); h.data.materials.append(silver); h.parent=root
    for p in (TF,TB,BF,BB,(-0.80,-0.22),(0.70,-0.22)):
        tube([(p[0],-Y,p[1]),(p[0],Y,p[1])],R if p in (TF,TB,BF,BB) else R*.8,red,root)
    tube([(1.02,-Y,1.46),(1.02,Y,1.46)],R*1.15,red,root)                    # handle bar
    tube([(1.02,-Y,1.46),(1.36,-Y,1.46)],R*1.35,red,root)                   # grip towards you
    tube([(1.02,Y,1.46),(1.36,Y,1.46)],R*1.35,red,root)
    root.location=(-0.12,0,-0.42)
    rot=bpy.data.objects.new("rot",None); bpy.context.collection.objects.link(rot); root.parent=rot
    rot.rotation_euler=(0,0,math.radians(-17))
    camera(sc,3.7,11); lights(); finish(sc,"i_shop_h")

if "book" in WHICH: book()
if "cart" in WHICH: cart()
