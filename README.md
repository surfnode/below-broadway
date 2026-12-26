# Below Broadway

You are a rat in Downtown Los Angeles, four inches off the ground. You can smell danger, remember every alley, and witness what happens to people. You cannot fix any of it. You can only remember.

![Below Broadway](docs/images/title.jpg)

This is a playable prologue, **The Cage**, made with Unreal Engine 5.9. It is a starting point, not a finished game. **The idea is that you build your own story, your own world and your own adventure for the rat**, by hand, with AI agents, or both. You can change the prologue too.

| | | |
|---|---|---|
| ![](docs/images/cage.jpg) | ![](docs/images/bus.jpg) | ![](docs/images/cold_hands.jpg) |
| 1. Fluorescent Wire: chew out of the cage without being heard | 2. Four Inches off the Tile: bring supper past the buses | 3. Cold Hands: save the one thing worth keeping |

## What is here

| | |
|---|---|
| `docs/BUILD_YOUR_OWN.md` | **Start here to make your own story or world** |
| `docs/PROLOGUE_AS_BUILT.md` | What happens in the prologue, with every line of dialogue |
| `docs/story/` | The original script, six planned chapters, design brief, technical and visual bibles |
| `AGENTS.md` | Short instructions for AI coding agents |
| `Source/BelowBroadway/` | The game code (C++) |
| `Source_Gen/scripts/` | Python that makes the models, sounds, voices and levels |
| `Source_Gen/scripts/stories/starter.py` | A tiny world to copy |

Only the prologue is built. The chapters in `docs/story/` are plans, and some technical ideas there were never used. Take them, change them or ignore them.

## Set up

You need Linux, Unreal Engine 5.9, Python 3.11 or newer with `venv`, and a graphics card that runs Unreal with Vulkan. It was made and tested on Linux only. The code is ordinary Unreal C++, but the helper scripts are Linux shell scripts, so Windows and Mac need their own versions.

```bash
git clone https://github.com/surfnode/below-broadway.git
cd below-broadway
UE_ROOT=/path/to/UE_5.9 ./setup.sh     # makes the characters, compiles, imports everything
UE_ROOT=/path/to/UE_5.9 ./play_prologue.sh
```

`UE_ROOT` can be left out if Unreal is in `~/Unreal/UE_5.9`. The imported assets in `Content/` are not in the repository because `setup.sh` makes them from `Source_Gen/`.

## Controls

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Move / look | WASD / mouse | Left / right stick |
| Zoom | Mouse wheel | |
| Jump, climb | Space | A |
| Run | Shift | RB |
| Flatten and crawl | Ctrl or C | LB |
| Smell | Right mouse or V | LT |
| Bite, gnaw, pick up | Left mouse or E | RT |
| Use (drink, eat, nudge) | F | X |
| Drop | Q | B |
| Show controls | H or Tab | View |
| Jump to scene 1, 2 or 3 | 1, 2, 3 | |

## Credits and licence

Recorded sounds are CC0; sources are in `Source_Gen/audio_src/CREDITS.md`. Voices are synthetic (Kokoro text-to-speech) and imitate no real person.

No licence has been chosen for the game itself yet. Until there is one, ask the owner before publishing or selling something made from it.
