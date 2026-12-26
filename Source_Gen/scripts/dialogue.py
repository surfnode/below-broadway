"""English voice lines, spoken by the local Kokoro model (Source_Gen/.models). Run with Source_Gen/.venv/bin/python dialogue.py
Texts must match the subtitles in BBPrologueDirector.cpp."""
import os, sys, numpy as np
from scipy.signal import resample_poly
sys.argv = sys.argv[:1]
from kokoro_onnx import Kokoro
from real_audio_fx import R, OUT, bp, verb, ROOM, ALLEY, trim, n1, wavfile
K = Kokoro(*[os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.models', f) for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin')])
#      voice, speed, pitch (<1 lower), echo, wet
WHO = dict(Worker=('am_fenrir', 1.05, 1.0, ROOM, .16), Pops=('am_onyx', .82, .93, ALLEY, .06), EMTA=('am_adam', .92, .95, ALLEY, .16), EMTB=('am_michael', 1.08, 1.04, ALLEY, .16))
LINES = dict(
    Worker_Phone="Nah, tell him Tuesday. I'm locking up right now.", Worker_Hear='Hang on. You hear that?', Worker_Again='There it is again.', Worker_Settle='Settle down in there!', Worker_Leave='Stupid rats.', Worker_Caught='Hey! Quit chewing on that!',
    Pops_Hello='There you are, little fella. Saved you some water.', Pops_Thanks='Well, look at that. You brought me supper.', Pops_Night="Get in here. It's cold out. Night, little fella.",
    EMTA_OverHere='Over here. By the wall.', EMTB_Sir='Sir? Sir, can you hear me?', EMTB_NoPulse="No pulse. He's cold. Probably been a couple hours.", EMTA_Pockets='Check his pockets for an I.D.', EMTB_Nothing='Nothing. Nobody even called him in.', EMTA_CallIt='Alright. Call it. Four fifty-two A.M.', EMTA_Rat='Whoa! Rat! Get outta here!')
for k, text in LINES.items():
    v, sp, pt, echo, wet = WHO[k.split('_')[0]]
    x, r = K.create(text, voice=v, speed=sp / pt, lang='en-us'); x = resample_poly(x.astype(float), R, int(round(r * pt)) if pt == 1 else int(round(r * pt)))
    x = verb(bp(trim(x, .01), 90, 9000), echo, wet); wavfile.write(os.path.join(OUT, f'VO_{k}.wav'), R, (n1(x) * .85 * 32767).astype(np.int16)); print(f'VO_{k:16s}{len(x) / R:5.2f}s')
print('DONE dialogue')
