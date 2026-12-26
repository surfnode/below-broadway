import unreal, os

S = 5.0
V = lambda x, y, z: unreal.Vector(x * S, y * S, z * S)

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

LES.load_level('/Game/Maps/L_Prologue_TheCage')
actors = EAS.get_all_level_actors()
print('VERIFY_ACTORS', len(actors))

dirs = [a for a in actors if a.get_class().get_name() == 'BBPrologueDirector']
assert len(dirs) == 1
d = dirs[0]
for prop in ('cage_corner_latch', 'worker_shadow_hand', 'fluorescent_light_actor',
             'dropped_bread_crust', 'bus_headlight_actor', 'pops_wedding_band',
             'emt_boot_patrol_a', 'emt_boot_patrol_b', 'emt_red_strobe_actor', 'emt_blue_strobe_actor'):
    assert d.get_editor_property(prop) is not None, f'Director.{prop} is None!'
print('VERIFY_DIRECTOR_WIRING OK (10/10 references wired)')

assert unreal.load_asset('/Game/Mesh/RatPlayable/RatPlayable/SkeletalMeshes/RatPlayable') is not None
assert unreal.load_asset('/Game/Mesh/RatSibling/RatSibling/SkeletalMeshes/RatSibling') is not None
assert unreal.load_asset('/Game/Mesh/RatSibling/RatSibling/SkeletalMeshes/RatSibling_Anim') is not None
print('VERIFY_RAT_MESHES OK (Hero + Sleeping Sibling)')

out_dir = os.path.join(PROJ, 'Source_Gen', 'previews')
os.makedirs(out_dir, exist_ok=True)
world = unreal.EditorLevelLibrary.get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

# Temporarily spawn a hero RatPlayable actor at each scene camera test spot so we visually verify fur, eye catchlights & lighting!
sk_rat = unreal.load_asset('/Game/Mesh/RatPlayable/RatPlayable/SkeletalMeshes/RatPlayable')
anim_idle = unreal.load_asset('/Game/Mesh/RatPlayable/RatPlayable/SkeletalMeshes/RatPlayableIdle')

def snap(name, cam_cm, look_cm, rat_cm=None, rat_yaw=0.0):
    tmp_rat = None
    if rat_cm is not None:
        tmp_rat = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, V(*rat_cm), unreal.Rotator(roll=0, pitch=0, yaw=rat_yaw))
        smc = tmp_rat.skeletal_mesh_component
        smc.set_skinned_asset_and_update(sk_rat)
        if anim_idle: smc.override_animation_data(anim_idle, True, True, 0.4, 1.0)
    rot = unreal.MathLibrary.find_look_at_rotation(V(*cam_cm), V(*look_cm))
    cap = EAS.spawn_actor_from_class(unreal.SceneCapture2D, V(*cam_cm), rot)
    cc = cap.capture_component2d
    cc.set_editor_property('texture_target', rt)
    cc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cc.set_editor_property('fov_angle', 50.0)
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, name + '.png')
    EAS.destroy_actor(cap)
    if tmp_rat: EAS.destroy_actor(tmp_rat)
    print('VERIFY_PREVIEW', os.path.join(out_dir, name + '.png'))

# 1. Scene 0.1: Inside sculpted tub with curled pine shavings, sleeping huddle, wire bars & hero rat!
snap('01_FluorescentWire_Cage_v2', (-18, -8, 97), (26, 12, 91), rat_cm=(2, 3, 88.3), rat_yaw=24.0)
# 2. Scene 0.2: Warm sodium Broadway sidewalk from Pops' clear alcove looking past bottle cap, milk crates, wet curb & neon!
snap('02_BroadwayOverhang_Pops_v2', (3312, 114, 24), (3255, 78, 16), rat_cm=(3294, 102, 15.5), rat_yaw=-142.0)
# 3. Scene 0.3: Looking out between the Teaser Curb.glb iron storm-drain bars onto the rainy wet Broadway asphalt!
snap('03_ColdHands_CurbDrain_v2', (9007, 56, 4.5), (9035, -35, 6.0))

print('VERIFY_ALL_OK')
