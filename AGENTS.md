# For AI agents

Below Broadway is an Unreal Engine 5.9 C++ game with a playable prologue. People use this repository to build their own stories for the rat. Read `docs/BUILD_YOUR_OWN.md` before making a world, and `docs/PROLOGUE_AS_BUILT.md` before changing the prologue.

**Commands** (run from the repository root; set `UE_ROOT` if Unreal is not in `~/Unreal/UE_5.9`)

- `./setup.sh`: first-time setup
- `./build_code.sh`: compile
- `STORY=<name> Source_Gen/scripts/build_level.sh`: build `stories/<name>.py`; without `STORY` it rebuilds the prologue map
- `STEPS=t|m|g|a|l`: textures, materials, models and sounds, sounds, level. `ONLY=Mesh1,Mesh2` limits model import
- `Source_Gen/scripts/playtest/run.sh <plan> <outdir> [null]`: play the real game; `null` runs without graphics

**Rules**

- Level scripts use real centimetres; the engine world is 5 times larger (`S = 5`).
- The maps are generated. Change the script, not only the `.umap`.
- `Content/` other than `Content/Maps/` is generated and ignored by git.
- Subtitles in `BBPrologueDirector.cpp` must match the lines in `dialogue.py`.
- Put a new story in its own file under `stories/` and its own map. Change the prologue only when asked.
- Check changes in the running game and look at the screenshots; a successful compile is not enough. Run at most three rendered games at once.
- A crash in the first ten frames of a playtest is a known problem of the test harness, which retries it.
- Paths can contain spaces, so quote them. Never commit personal paths, keys, or sounds and models without a known licence.

**Licence:** code is MIT, story and art are CC BY 4.0 (see the README). Keep the credit to Below Broadway in anything built from it.

**Tone:** camera low, animals never speak, people are treated with dignity.
