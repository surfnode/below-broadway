# runs inside `UnrealEditor -game` via console `py`; drives the real game and takes screenshots
import unreal, os
OUT=os.environ['BB_OUT']
st={'t':0.0,'i':0,'inj':[]}
def find(cls):
    for o in unreal.ObjectIterator(cls):
        try:
            if not o.get_name().startswith('Default__') and o.get_world(): return o
        except Exception: pass
def acts(): return {a.get_name():a for a in unreal.ObjectIterator(unreal.InputAction)}
PLAN=eval(open(os.environ['BB_PLAN']).read())
def cmd(w,c): unreal.SystemLibrary.execute_console_command(w,c)
def tick(dt):
    try:
        rat=find(unreal.BBRatPawn); d=find(unreal.BBPrologueDirector)
        if not rat: return   # d is None in worlds without the prologue director
        w=rat.get_world(); st['t']+=dt
        while st['i']<len(PLAN) and PLAN[st['i']][0]<=st['t']:
            _,k,*a=PLAN[st['i']]; st['i']+=1
            if k=='scene': d.start_scene(getattr(unreal.PrologueScene,a[0]))
            elif k=='hold': st['inj']=a[0]
            elif k=='tp': rat.set_actor_location_and_rotation(unreal.Vector(*[c*5 for c in a[0]]),unreal.Rotator(0,0,a[1]),False,True); rat.get_controller().set_control_rotation(unreal.Rotator(0,a[2] if len(a)>2 else 0,a[1]))
            elif k=='shot':
                cmd(w,'HighResShot 1280x720 filename="%s/%s.png"'%(OUT,a[0]))
                l=rat.get_actor_location(); print('BBSHOT',a[0],[round(v/5,1) for v in (l.x,l.y,l.z)])
            elif k=='py': exec(a[0],globals(),{'rat':rat,'d':d,'w':w,'unreal':unreal})
            elif k=='cam':   # detached observer camera: cam_cm, look_cm, focal
                mc=rat.macro_camera; mc.set_component_tick_enabled(False); cc=[c for c in rat.get_components_by_class(unreal.CineCameraComponent)][0]
                KW=unreal.DetachmentRule.KEEP_WORLD
                cc.detach_from_component(KW,KW,KW); p=unreal.Vector(*[c*5 for c in a[0]]); q=unreal.Vector(*[c*5 for c in a[1]])
                cc.set_world_location_and_rotation(p,unreal.MathLibrary.find_look_at_rotation(p,q),False,True); cc.set_editor_property('current_focal_length',a[2]); cc.set_editor_property('current_aperture',8.0)
                fs=cc.get_editor_property('focus_settings'); fs.set_editor_property('manual_focus_distance',(q-p).length()); cc.set_editor_property('focus_settings',fs)
            elif k=='pos':
                l=rat.get_actor_location(); m=rat.character_movement; print('BBPOS',a[0],[round(v/5,2) for v in (l.x,l.y,l.z)],'half',round(rat.capsule_component.get_unscaled_capsule_half_height()/5,2),'flat',m.get_editor_property('is_flattened'),str(m.movement_mode))
            elif k=='ovl':
                ok=unreal.SystemLibrary.capsule_overlap_actors(w,unreal.Vector(*[c*5 for c in a[0]]),19,31,[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1,unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2],unreal.Actor,[rat])
                print('BBOVL',a[0],[x.get_actor_label() if hasattr(x,'get_actor_label') else x.get_name() for x in (ok or [])],[x.static_mesh_component.static_mesh.get_name() for x in (ok or []) if isinstance(x,unreal.StaticMeshActor)])
            elif k=='tr':
                h=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(a[0]*5,a[1]*5,a[2]*5),unreal.Vector(a[0]*5,a[1]*5,-200),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[rat],unreal.DrawDebugTrace.NONE,True)
                t=h.to_tuple() if h else None; print('BBTR',a,(round(t[4].z/5,2), t[9].get_name() if t[9] else None, t[9].static_mesh_component.static_mesh.get_name() if isinstance(t[9],unreal.StaticMeshActor) else '') if t else 'NOTHING')
            elif k=='cmd': cmd(w,a[0])
            elif k=='quit': cmd(w,'quit')
        if st['inj']:
            pc=unreal.GameplayStatics.get_player_controller(w,0)
            sub=[o for o in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem) if not o.get_name().startswith('Default__')][0]
            A=acts()
            for n,x,y in st['inj']: sub.inject_input_vector_for_action(A[n],unreal.Vector(x,y,0),[],[])
    except Exception as e:
        print('BBERR',repr(e))
unreal.register_slate_post_tick_callback(tick); print('BBPROBE armed')
