"""Sound effects cut from real CC0 recordings (sources and authors: audio_src/CREDITS.md). Run after prologue_audio.py; replaces its synthetic versions.
Run with Source_Gen/.venv/bin/python. Recordings live in audio_src/, one file per source clip."""
from real_audio_fx import *

# rat
save('SFX_RatChirp', env(pitch(trim(rec('rat_chirp')), 1.0)), .4); save('SFX_RatPain', env(trim(rec('rat_pain'))), .7)
br = rec('breath'); sn = [bp(env(pitch(loudest(br, .30), r), .02, .05), 900, 7000) for r in (2.6, 2.9, 2.5, 3.1)]; save('SFX_RatSniff', lay(.62, *[(t, g, c) for t, g, c in zip((.02, .16, .29, .44), (.8, 1, .7, .9), sn)]), .55)
save('SFX_RatScurry', env(bp(pitch(trim(rec('step_soft')), 2.4)[:int(.09 * R)], 500), .001, .03), .55); save('SFX_ClawClimb', env(bp(pitch(trim(rec('step_soft')), 3.2)[:int(.07 * R)], 1800), .001, .02) , .5)
save('SFX_ShavingsRustle', env(pitch(trim(rec('step_sand')), 1.7)[:int(.2 * R)], .004, .06), .55)
save('SFX_Eat', env(loudest(rec('eating'), 1.15), .02, .15), .8)
save('SFX_WaterLap', lay(1.3, *[(t, g, env(pitch(trim(rec(f)), r))) for t, g, f, r in ((.05, .9, 'water_a', 1.9), (.30, 1, 'water_b', 1.7), (.55, .8, 'water_a', 2.1), (.80, .95, 'water_b', 1.9), (1.02, .7, 'water_a', 2.0))]), .7)
# plastic, latch, lid
save('SFX_GnawPlastic', verb(lay(.2, (0, 1, env(pitch(trim(rec('plastic_tick')), 1.25)[:int(.15 * R)])), (.015, .7, env(trim(rec('crack_small'))[:int(.12 * R)]))), ROOM, .12), .75)
save('SFX_LatchSnap', verb(lay(.7, (0, 1, trim(rec('crack_big'))), (.03, .8, trim(rec('clasp'))), (.12, .5, trim(rec('plastic_drop')))), ROOM, .22), .88)
save('SFX_LidSlap', verb(lay(.5, (0, 1, trim(rec('lid_hit'))), (0, .8, bp(pitch(trim(rec('hand_hit')), .8), None, 2500)), (.05, .35, trim(rec('plastic_drop')))), ROOM, .25), .92)
# people
st = trim(rec('step_boot')); hv = bp(pitch(trim(rec('hand_hit')), .55), None, 220)
save('SFX_WorkerFootstep', verb(lay(.4, (0, 1, pitch(st, .9)), (0, .55, hv)), ROOM, .2), .8); save('SFX_EMTBootThud', verb(lay(.45, (0, 1, pitch(st, .8)), (0, .8, hv)), ALLEY, .25), .9)
save('SFX_PopsBreathing', loop(fill(bp(pitch(br, .72), 90, 3200), 9.)), .4)
save('SFX_TwoFingerTap', verb(lay(.8, (.1, 1, bp(trim(rec('card_tap')), None, 2600)), (.38, .8, bp(trim(rec('card_tap')), None, 2300))), ALLEY, .1), .8)
# street
rain = loop(rec('rain', 0, 12.)); save('SFX_RainNightAmbience', rain, .45)
t = np.arange(int(4.4 * R)) / R; e = np.exp(-((t - 2.1) / .85) ** 2); tr = fill(loudest(rec('traffic'), 4.2), 4.6)[:len(t)]; en = fill(rec('engine', 1.1, 1.4), 7.); bus = n1(pitch(tr, .8)[:len(t)] if len(pitch(tr, .8)) >= len(t) else tr) + .9 * n1(bp(pitch(en, .6), 30, 900))[:len(t)]
save('SFX_BusRoar', verb(bus * (e + .06), ALLEY, .2), .95)
die = bp(pitch(en, .62), 30, 2400)[:int(5 * R)]; save('SFX_EMTDiesel', verb(lay(5., (0, .55, env(die, .3, .8)), (.7, 1, trim(rec('van_door'))), (1.25, .95, pitch(trim(rec('van_door')), .94))), ALLEY, .2), .85)
# an ambulance wail is an electronic tone through a horn speaker, so it is built the same way: sweep, horn band, distance, street echo
t = np.arange(int(7 * R)) / R; f = 1100 + 450 * np.sin(2 * np.pi * t / 4.3 - 1.2); ph = 2 * np.pi * np.cumsum(f * (1 + .012 * np.clip((t - 1) / 5, 0, 1))) / R; w = bp(np.tanh(2.2 * np.sin(ph)) + .25 * np.sin(2 * ph), 550, 3400) * (.12 + .88 * np.clip(t / 4.5, 0, 1) ** 2) * np.clip((7 - t) / 1.2, 0, 1); save('SFX_EMTSirens', verb(w, ALLEY, .5), .55)
# ring
save('SFX_RingClink', verb(env(pitch(trim(rec('ring')), 1.25)[:int(.7 * R)], .001, .3), ALLEY, .15), .75)
save('SFX_RingSkitter', verb(lay(1.5, (0, 1, trim(rec('coin'))), (.25, .5, pitch(trim(rec('ring')), 1.35)[:int(.5 * R)]), (.55, .3, pitch(trim(rec('ring')), 1.5)[:int(.4 * R)])), ALLEY, .2), .85)
# back room: real rain heard through a roof, with a faint 120 Hz ballast
x = loop(bp(rec('gutter', 0, 14.), 60, 700)); t = np.arange(len(x)) / R; save('SFX_FluorescentBuzz', n1(x) + .05 * np.sin(2 * np.pi * 120 * np.round(len(x) / R * 120) / (len(x) / R * 120) * t), .3)
print('DONE real_audio')
