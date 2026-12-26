# Build your own story

Run `./setup.sh` once first (see the README).

## 1. Make a world

```bash
cp Source_Gen/scripts/stories/starter.py Source_Gen/scripts/stories/my_story.py
# in my_story.py change MAP to '/Game/Maps/L_MyStory'
STORY=my_story Source_Gen/scripts/build_level.sh     # prints DONE_OK, or PYFAIL and the reason
./play_prologue.sh L_MyStory
```

You can also open the map with `./play_prologue.sh --editor` and place things by hand. Rebuilding from the script replaces the map, so choose one way per map.

Positions are real centimetres: x along the alley, y across it, z up. The script multiplies by 5, because the world is built at five times real size. Useful pieces, all from `ue_build_prologue.py`:

| Call | Gives you |
|---|---|
| `new_world()` | An empty night with fog, soft light and camera exposure |
| `spawn_broadway_stage(x, 'Label')` | The whole street and alley, starting at x |
| `put_sm('Crates', (x, y, z))` | Any model in `Source_Gen/meshes` |
| `put_light('p', position, target, brightness, colour, reach)` | A point (`p`), spot (`s`) or rectangle (`r`) light |
| `put_interact(position, model, type, name, 'Prompt', reach)` | Something to use with F |
| `put_scent(position, direction, unreal.ScentType.AMBER, name)` | A smell trail |
| `put_crumb(position, name)` | A hidden crumb |
| `BBRelicActor` (see the starter) | Something to carry in the mouth |

## 2. Give it a story

The starter world is a place without goals. In the prologue, `ABBPrologueDirector` (`BBPrologueDirector.h` and `.cpp`) runs the story. For your own, either change it or write a new director next to it. It listens for:

- `OnInteractTriggered` on interactables: the player used something
- `OnZoneEntered` on `ABBZoneTriggerActor`: the rat reached a place
- gnawing progress, noise and picking up or dropping: see `BindWorldActors()`

`StartScene()` places the rat and resets the scene. `UpdateScene01()` to `03()` run each frame. `GetObjective()` supplies the goal text and marker, `ShowBanner()` shows a message, and `Say()` plays a voice line with its subtitle. The on-screen goal is drawn by `BBHUD.cpp`, which looks for `ABBPrologueDirector`, so a new director needs the same hook there. Compile with `./build_code.sh`.

## 3. Add models, sounds and voices

- **Models:** put a `.glb` in `Source_Gen/meshes`, then `ONLY=MyModel STEPS=g Source_Gen/scripts/build_level.sh`. The material slot `Name` uses the material `M_Name`. Solid objects with complicated shapes go in `complex_col`, and surfaces the rat can climb in `CLIMBABLE`, both in `ue_build_prologue.py`.
- **Sounds:** put a `.wav` in `Source_Gen/audio`, then `ONLY=none STEPS=a Source_Gen/scripts/build_level.sh`. Add the source and licence to `Source_Gen/audio_src/CREDITS.md`.
- **Voices:** `dialogue.py` speaks the lines with the free Kokoro model. Install `kokoro-onnx` and `soundfile` and put `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx project's releases in `Source_Gen/.models/`. You can also record your own `.wav` files. Do not copy a real person's voice without permission.
- **People and the rat:** `human.py` and `rat_playable.py` build the bodies and their movement.

## 4. Test it

`playtest/run.sh` plays the real game with scripted input and saves screenshots:

```bash
BB_MAP=/Game/Maps/L_Starter Source_Gen/scripts/playtest/run.sh Source_Gen/scripts/playtest/plan_starter.txt /tmp/starter_test
```

A plan is a list of timed steps: `tp` moves the rat, `hold` presses buttons, `shot` takes a picture, `quit` ends. The other `plan_*.txt` files play through the prologue.

## Ideas

Another animal's view of the same night. The six months between scenes 1 and 2. What the ring meant. A different city. One of the six chapters in `story/`. Something with no people at all.
