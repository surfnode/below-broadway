"""A tiny world to copy: one stretch of Broadway, somewhere to start, food to follow the smell to, water to drink.
Build:  STORY=starter Source_Gen/scripts/build_level.sh      Play:  ./play_prologue.sh L_Starter
To begin your own, copy this file to stories/<your_story>.py and change MAP. Positions are centimetres: x along the alley,
y across it (street below 40, sidewalk above), z up. The sidewalk is 15 cm high."""
import os, sys, unreal
sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Source_Gen', 'scripts'))
from ue_build_prologue import *

MAP = '/Game/Maps/L_Starter'

def build():
    world = new_world()
    spawn_broadway_stage(0, 'Street')                                              # street, curb, walls, props, lights
    put_sm('PopsDuffel', (322, 118, 15.1))                                         # any mesh from Source_Gen/meshes by name
    put_light('p', (296, 105, 38), None, 20.0, (1.0, .58, .22), 220.0, source_radius=12, cast_shadows=False)
    put_interact((282, 100, 15.2), 'BottleCap', unreal.BBInteractType.DRINK_WATER, 'Water', 'Drink', 24.0)
    put_interact((292, 93, 15.2), 'SaltineCracker', unreal.BBInteractType.EAT_CRACKER, 'Cracker', 'Eat the cracker', 22.0, True)
    crust = EAS.spawn_actor_from_class(unreal.load_class(None, '/Script/BelowBroadway.BBRelicActor'), V(-48, 28, .4), R(0, 22, 0))   # something to carry
    crust.get_editor_property('relic_mesh').set_static_mesh(load_sm('BreadCrust')); crust.set_editor_property('is_pops_relic', False); crust.set_editor_property('item_display_name', 'Bread Crust')
    put_scent((275, 88, 15.5), -162, unreal.ScentType.AMBER, 'SmellA'); put_scent((95, 36, 1.0), -174, unreal.ScentType.AMBER, 'SmellB')
    EAS.spawn_actor_from_class(unreal.PlayerStart, V(300, 90, 22), R(0, -135, 0))
    assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP); print('DONE_LEVEL', MAP)

try: build(); print('DONE_OK')
except Exception:
    import traceback
    for l in traceback.format_exc().splitlines(): print('PYFAIL ' + l)
