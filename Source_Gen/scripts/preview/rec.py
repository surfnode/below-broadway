# Records the real game for the preview film. Runs inside `UnrealEditor -game -DeterministicAudio -UseFixedTimeStep` via console `py`.
# A take (takes.py) is a generator: it steers the rat with injected input like a player would and yields once per frame.
import unreal, os, math, traceback
OUT=os.environ['BB_OUT']; TAKE=os.environ['BB_TAKE']; FPS=float(os.environ['BB_FPS']); SHOTS=os.environ['BB_SHOTS']
DT=1/FPS; GS=unreal.GameplayStatics
def find(cls):
    for o in unreal.ObjectIterator(cls):
        try:
            if not o.get_name().startswith('Default__') and o.get_world(): return o
        except Exception: pass
class G: pass
g=G(); g.t=0.; g.owed=0.; g.keys={}; g.move=(0,0); g.yaw=None; g.pitch=None; g.vy=0.; g.vp=0.; g.rec=None; g.gen=None; g.k=5.
def wrap(a): return (a+180)%360-180
def pos(): l=g.rat.get_actor_location(); return (l.x/5,l.y/5,l.z/5)
def wait(s):
    for _ in range(round(s*FPS)): yield
def until(f,limit=30):
    n=0
    while not f() and n<limit*FPS: n+=1; yield
    if n>=limit*FPS: print('BBNOTE',round(g.t,2),'until() timed out')
def key(**k):
    for a,v in k.items():
        if v: g.keys['IA_'+a]=float(v)
        else: g.keys.pop('IA_'+a,None)
def tap(a,s=.12):
    key(**{a:1}); yield from wait(s); key(**{a:0}); yield
def tp(p,yaw,pitch=0):
    g.rat.set_actor_location_and_rotation(unreal.Vector(*[c*5 for c in p]),unreal.Rotator(0,0,yaw),False,True); g.pc.set_control_rotation(unreal.Rotator(0,pitch,yaw)); g.yaw=yaw; g.pitch=pitch; g.vy=g.vp=0.; g.move=(0,0)
def look(yaw=None,pitch=None,k=None):
    if yaw is not None: g.yaw=yaw
    if pitch is not None: g.pitch=pitch
    if k: g.k=k
def go(pts,speed=1.,near=7.,cam=0.,limit=25,stop=True,when=None):
    """Walk through points; the camera swings round behind the rat (plus `cam` degrees)."""
    n=0
    for x,y in pts:
        while n<limit*FPS:
            px,py,_=pos(); dx,dy=x-px,y-py
            if math.hypot(dx,dy)<near or (when and when()): break
            h=math.degrees(math.atan2(dy,dx)); g.yaw=h+cam; r=math.radians(wrap(h-g.pc.get_control_rotation().yaw)); g.move=(math.sin(r)*speed,math.cos(r)*speed); n+=1; yield
    if n>=limit*FPS: print('BBNOTE',round(g.t,2),'go() timed out at',[round(v) for v in pos()],'to',pts)
    if stop: g.move=(0,0)
def cam(p,q,mm,p2=None,q2=None,dur=0,ap=5.6):
    """Observer camera, optionally drifting p->p2."""
    r=g.rat; r.macro_camera.set_component_tick_enabled(False); c=r.get_components_by_class(unreal.CineCameraComponent)[0]; K=unreal.DetachmentRule.KEEP_WORLD; c.detach_from_component(K,K,K); n=max(1,round(dur*FPS))
    for i in range(n):
        u=i/n; P,Q=[unreal.Vector(*[(a+(b-a)*u)*5 for a,b in zip(s,e or s)]) for s,e in ((p,p2),(q,q2))]
        c.set_world_location_and_rotation(P,unreal.MathLibrary.find_look_at_rotation(P,Q),False,True); c.set_editor_property('current_focal_length',mm); c.set_editor_property('current_aperture',ap); f=c.get_editor_property('focus_settings'); f.set_editor_property('manual_focus_distance',(Q-P).length()); c.set_editor_property('focus_settings',f); yield
def scene(n): g.d.start_scene(getattr(unreal.PrologueScene,('SCENE01_FLUORESCENT_WIRE','SCENE02_FOUR_INCHES_TILE','SCENE03_COLD_HANDS')[n-1]))
def nohud(): g.pc.get_hud().set_editor_property('show_hud',False)
def shoot():   # BMP on purpose: the engine compresses PNG on the game thread, a quarter second per 1080p frame
    if not os.environ.get('BB_DRY'): unreal.SystemLibrary.execute_console_command(g.w,'Shot filename="%s/%05d.bmp" -nosuffix'%(SHOTS,g.n))
    g.n+=1
def start(): g.n=0; g.rec=g.t; unreal.AudioMixerLibrary.start_recording_output(g.w,120.); print('BBREC start')
def stop():
    unreal.AudioMixerLibrary.stop_recording_output(g.w,unreal.AudioRecordingExportType.WAV_FILE,'audio',''); g.rec=None; print('BBREC stop frames',g.n)
    open(OUT+'/range.txt','w').write(f'{g.n}\n')
def trace():
    if g.rec is not None and int(g.t*1.0)!=int((g.t-DT)*1.0): mark('.')
def mark(name): print('BBMARK',round(g.t-(g.rec or g.t),2),name,'pos',[round(v) for v in pos()],'noise',round(g.d.noise_level,2),'detect',round(g.d.detection_level,2),'caught',g.d.times_caught,'crumbs',g.d.crumbs_found,'carry',int(g.rat.carry_comp.is_carrying_any_item()),'climb',int(g.rat.character_movement.get_editor_property('is_climbing')),str(g.d.banner)[:30])
def frame(_):
    if g.gen is False: return
    try:
        if not g.gen:
            g.rat=find(unreal.BBRatPawn); g.d=find(unreal.BBPrologueDirector)
            if not g.rat or not g.d: return
            g.w=g.rat.get_world(); g.pc=GS.get_player_controller(g.w,0); g.sub=find(unreal.EnhancedInputLocalPlayerSubsystem) or [o for o in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem) if not o.get_name().startswith('Default__')][0]
            g.A={a.get_name():a for a in unreal.ObjectIterator(unreal.InputAction)}; ns=dict(globals()); exec(open(os.environ['BB_DIR']+'/takes.py').read(),ns); g.gen=ns[TAKE]()
        g.t+=DT
        # The offline audio device renders 1/30 s per update whatever the frame rate (it samples the delta before -FPS applies): update it only as often as that adds up
        g.owed+=DT; due=g.owed>=1/30-1e-6; g.owed-=1/30 if due else 0; unreal.SystemLibrary.execute_console_command(g.w,'au.nrt.RenderEveryTick %d'%due)
        if os.environ.get('BB_DRY'): trace()
        try: next(g.gen)
        except StopIteration:
            if g.rec is not None: stop()
            g.gen=False; unreal.SystemLibrary.execute_console_command(g.w,'quit'); return
        if g.rec is not None: shoot()
        for n,v in g.keys.items(): g.sub.inject_input_vector_for_action(g.A[n],unreal.Vector(v,0,0),[],[])
        if g.move!=(0,0): g.sub.inject_input_vector_for_action(g.A['IA_Move'],unreal.Vector(g.move[0],g.move[1],0),[],[])
        c=g.pc.get_control_rotation()   # critically damped camera hand
        for a,tgt,cur in (('vy',g.yaw,c.yaw),('vp',g.pitch,c.pitch)):
            if tgt is None: continue
            e=wrap(tgt-cur); v=getattr(g,a); v+=(g.k*g.k*e-2*g.k*v)*DT; setattr(g,a,v)
        g.pc.set_control_rotation(unreal.Rotator(0,wrap(c.pitch)+g.vp*DT,c.yaw+g.vy*DT))
    except Exception: print('BBERR',repr(traceback.format_exc())); g.gen=False; unreal.SystemLibrary.execute_console_command(g.rat.get_world(),'quit')
unreal.register_slate_post_tick_callback(frame); print('BBREC armed')
