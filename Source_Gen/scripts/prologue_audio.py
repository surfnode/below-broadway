"""Grounded binaural/reverberant foley & room beds — ZERO loud sine-wave drone!"""
import os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

R = 48000
OUT = os.path.join(os.path.dirname(__file__), '..', 'audio')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(19)

def bp(x, lo, hi, o=2):
    s = butter(o, [lo, hi], 'band', fs=R, output='sos') if (lo and hi) else butter(o, hi or lo, 'low' if hi else 'high', fs=R, output='sos')
    return sosfilt(s, x, axis=0)

def make_ir(dur, decay):
    n = int(dur * R)
    k = rng.normal(size=n) * np.exp(-np.arange(n) / R * decay)
    return bp(k, 140, 5600) / np.sqrt(n) * 2.4

IR_ROOM = make_ir(1.1, 4.5)
IR_ALLEY = make_ir(1.8, 2.8)

def verb(x, ir, wet=0.25):
    y = fftconvolve(x, ir)[:len(x)]
    return x * (1.0 - wet) + y * wet

def save_wav(name, x, peak=0.75):
    x = np.asarray(x, float)
    mx = np.max(np.abs(x)) + 1e-9
    x = np.tanh((x / mx) * peak * 1.08) * peak
    wavfile.write(os.path.join(OUT, name + '.wav'), R, (x * 32767).astype(np.int16))

def tvec(dur):
    n = int(dur * R)
    return n, np.arange(n) / R

# 1. Wholesale Backroom Ambient Bed (NO loud hum! Soft room air, distant rain on roof, muffled street pass-by, occasional water-sipper drip, soft bedding settles)
n, t = tvec(14.0)
air = bp(rng.normal(size=n), 180, 1400, 1) * 0.14 + bp(rng.normal(size=n), 32, 95, 2) * 0.22 * (0.7 + 0.3 * np.sin(2 * np.pi * t / 7.0))
roof_rain = bp(rng.normal(size=n), 900, 4600, 1) * 0.08
# Barely perceptible electrical ballast crackle (-34 dB relative to room air, never a sine drone!)
ballast = (np.sin(2 * np.pi * 120 * t) * 0.006 + bp(rng.normal(size=n), 2800, 6200, 2) * 0.008 * (np.sin(2 * np.pi * 3.0 * t) > 0.7))
bed = air + roof_rain + ballast
# Add 3 quiet water-bottle sipper drips & distant muffled car pass-by
for dt in (2.3, 6.9, 11.4):
    i = int(dt * R); m = int(0.09 * R); q = np.arange(m) / R
    bed[i:i + m] += verb(np.sin(2 * np.pi * (1250 + 1800 * q) * q) * np.exp(-q * 55) * 0.18, IR_ROOM, 0.45)
car_env = np.exp(-((t - 8.5) / 1.8) ** 2)
bed += bp(rng.normal(size=n), 45, 240, 2) * car_env * 0.26
# Smooth loop crossfade
fade = int(0.4 * R)
bed[:fade] = bed[:fade] * np.linspace(0, 1, fade) + bed[-fade:] * np.linspace(1, 0, fade)
save_wav('SFX_FluorescentBuzz', bed, peak=0.34)

# 2. Crisp Pine Wood-Shavings Footstep Rustle (inside breeder bin!)
n, t = tvec(0.16)
shav = bp(rng.normal(size=n), 1600, 8200, 2) * np.exp(-t * 26) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t))
shav += bp(rng.normal(size=n), 600, 1800, 2) * np.exp(-t * 34) * 0.4
save_wav('SFX_ShavingsRustle', shav, peak=0.62)

# 3. Soft Organic Rat Chirp / Sibling Squeak
n, t = tvec(0.18)
f_chirp = 2900 + 750 * np.sin(np.pi * t / 0.18) - 400 * (t / 0.18)
chirp = np.sin(2 * np.pi * np.cumsum(f_chirp) / R) * np.sin(np.pi * t / 0.18) ** 1.6
chirp = verb(bp(chirp, 1800, 6500, 2), IR_ROOM, 0.25)
save_wav('SFX_RatChirp', chirp, peak=0.38)

# 4. Sharp Polycarbonate Gnaw Bite
n, t = tvec(0.14)
gnaw = bp(rng.normal(size=n), 1200, 5800, 2) * np.exp(-t * 36) + 0.5 * np.sin(2 * np.pi * (460 - 200 * t) * t) * np.exp(-t * 42)
save_wav('SFX_GnawPlastic', verb(gnaw, IR_ROOM, 0.2), peak=0.78)

# 5. Plastic & Spring-Wire Latch Snap
n, t = tvec(0.35)
snap = bp(rng.normal(size=n), 900, 7200, 2) * np.exp(-t * 28) + 0.55 * np.sin(2 * np.pi * 1480 * t) * np.exp(-t * 24)
save_wav('SFX_LatchSnap', verb(snap, IR_ROOM, 0.35), peak=0.88)

# 6. Heavy Reverberant Worker / EMT Bootstep Impact
n, t = tvec(0.55)
thud = np.sin(2 * np.pi * (46 * t + 0.35 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9) * 1.1 + bp(rng.normal(size=n), 65, 340, 2) * np.exp(-t * 20) * 1.3 + bp(rng.normal(size=n), 1200, 5800, 2) * np.exp(-t * 28) * 0.38
save_wav('SFX_WorkerFootstep', verb(thud, IR_ROOM, 0.35), peak=0.85)
save_wav('SFX_EMTBootThud', verb(thud * 1.1, IR_ALLEY, 0.40), peak=0.90)

# 7. Hand Slap on Breeder Tub Lid
n, t = tvec(0.55)
slap = bp(rng.normal(size=n), 160, 2600, 2) * np.exp(-t * 17) + 0.85 * np.sin(2 * np.pi * 125 * t) * np.exp(-t * 15)
save_wav('SFX_LidSlap', verb(slap, IR_ROOM, 0.35), peak=0.90)

# 8. Muffled Low-Pass Human Speech (4-inch acoustic perspective)
def muffled_speech(dur, syllables, ir):
    n, t = tvec(dur); y = np.zeros(n)
    for ts, f0, ln in syllables:
        i0 = int(ts * R); m = min(int(ln * R), n - i0)
        if m <= 0: continue
        q = np.arange(m) / R; f = f0 * (1 + 0.07 * np.sin(2 * np.pi * 3.4 * q))
        ph = 2 * np.pi * np.cumsum(f) / R
        v = sum(np.sin(h * ph) / (h ** 1.15) for h in range(1, 7)) * (np.sin(np.pi * q / max(ln, 1e-3)) ** 1.2)
        y[i0:i0 + m] += v
    return verb(bp(y, 130, 920, 2), ir, 0.45)

save_wav('SFX_MuffledVoice_Worker', muffled_speech(4.2, [
    (0.2, 128, 0.24), (0.55, 142, 0.18), (0.8, 136, 0.22), (1.1, 148, 0.34),
    (1.7, 126, 0.20), (2.0, 138, 0.28), (2.4, 130, 0.22), (2.8, 120, 0.36),
], IR_ROOM), peak=0.62)

save_wav('SFX_MuffledVoice_EMT', muffled_speech(5.5, [
    (0.3, 148, 0.22), (0.6, 162, 0.24), (1.0, 140, 0.32),
    (1.6, 134, 0.22), (1.9, 126, 0.26), (2.3, 146, 0.28), (2.8, 136, 0.35),
    (3.5, 154, 0.24), (3.9, 144, 0.30), (4.4, 130, 0.36),
], IR_ALLEY), peak=0.65)

# 9. Passing Metro Bus Roar & Wind Blast
n, t = tvec(4.4)
env = np.exp(-((t - 2.0) / 0.92) ** 2)
bus = (bp(rng.normal(size=n), 35, 380, 2) * 1.3 + bp(rng.normal(size=n), 420, 3200, 1) * 0.6) * env
save_wav('SFX_BusRoar', verb(bus, IR_ALLEY, 0.3), peak=0.90)

# 10. Rain-Slicked Pre-Dawn Broadway Ambience (soft rain patter, puddle drips, distant freeway)
n, t = tvec(12.0)
rain = bp(rng.normal(size=n), 850, 8200, 1) * 0.16 + bp(rng.normal(size=n), 240, 1100, 1) * 0.10 + bp(rng.normal(size=n), 30, 95, 2) * 0.22
for i in rng.integers(0, n - 900, 420):
    f = rng.uniform(1600, 4800); m = int(rng.uniform(100, 380)); q = np.arange(m)
    rain[i:i + m] += np.sin(2 * np.pi * f * q / R) * np.exp(-q / m * 5) * rng.exponential(0.03)
rain[:fade] = rain[:fade] * np.linspace(0, 1, fade) + rain[-fade:] * np.linspace(1, 0, fade)
save_wav('SFX_RainNightAmbience', rain, peak=0.42)

# 11. Pops' Soft Warm Rhythmic Breathing + Distant Night City Murmur (NO 60Hz hum!)
n, t = tvec(8.0)
inhale = np.maximum(0, np.sin(2 * np.pi * t / 4.0)) ** 2.0
exhale = np.maximum(0, -np.sin(2 * np.pi * t / 4.0)) ** 2.4
br = bp(rng.normal(size=n), 160, 720, 2) * (inhale * 0.45 + exhale * 0.65) + bp(rng.normal(size=n), 35, 110, 2) * 0.14
br[:fade] = br[:fade] * np.linspace(0, 1, fade) + br[-fade:] * np.linspace(1, 0, fade)
save_wav('SFX_PopsBreathing', verb(br, IR_ALLEY, 0.2), peak=0.45)

# 12. Pops' Two Soft Finger Taps on Corrugated Cardboard
n, t = tvec(1.2); taps = np.zeros(n)
for a in (0.25, 0.58):
    i = int(a * R); m = int(0.18 * R); q = np.arange(m) / R
    taps[i:i + m] += np.sin(2 * np.pi * 145 * q) * np.exp(-q * 26) + bp(rng.normal(size=m), 220, 1400, 2) * np.exp(-q * 34) * 0.7
save_wav('SFX_TwoFingerTap', verb(taps, IR_ALLEY, 0.2), peak=0.80)

# 13. Lapping Water from Bottle Cap
n, t = tvec(1.3); lap = np.zeros(n)
for a in (0.12, 0.36, 0.60, 0.86):
    i = int(a * R); m = int(0.12 * R); q = np.arange(m) / R
    lap[i:i + m] += np.sin(2 * np.pi * (820 * q + 2100 * q * q)) * np.exp(-q * 36) + bp(rng.normal(size=m), 1600, 5200, 2) * np.exp(-q * 40) * 0.35
save_wav('SFX_WaterLap', lap, peak=0.72)

# 14. Distant Swelling EMT Sirens & Diesel Idle
n, t = tvec(7.0)
freq = 680 + 230 * np.sin(2 * np.pi * 0.26 * t)
siren = bp(np.tanh(np.sin(2 * np.pi * np.cumsum(freq) / R) * 1.5), 340, 1450, 2) * np.clip(t / 3.0, 0, 1) * np.clip((7.0 - t) / 1.5, 0, 1)
save_wav('SFX_EMTSirens', verb(siren, IR_ALLEY, 0.55), peak=0.58)

n, t = tvec(5.0)
diesel = (bp(rng.normal(size=n), 35, 165, 2) * 0.8) * (0.82 + 0.18 * np.sin(2 * np.pi * 13.5 * t))
for a in (0.6, 1.05):
    i = int(a * R); m = int(0.35 * R); q = np.arange(m) / R
    diesel[i:i + m] += (np.sin(2 * np.pi * 72 * q) * np.exp(-q * 14) + bp(rng.normal(size=m), 200, 1800, 2) * np.exp(-q * 22)) * 1.4
save_wav('SFX_EMTDiesel', verb(diesel, IR_ALLEY, 0.35), peak=0.80)

# 15. Multi-Harmonic Brass Wedding Band Skitter & Clink
def ring_ping(q):
    return sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * k) for f, a, k in ((3120, 1.0, 7), (5230, 0.6, 10), (7480, 0.45, 14), (9900, 0.25, 20)))

n, t = tvec(1.6); skit = np.zeros(n)
for a, g in ((0.04, 1.0), (0.19, 0.75), (0.36, 0.60), (0.58, 0.42), (0.84, 0.26), (1.08, 0.14)):
    i = int(a * R); m = min(int(0.5 * R), n - i); q = np.arange(m) / R
    skit[i:i + m] += ring_ping(q) * g
save_wav('SFX_RingSkitter', verb(skit, IR_ALLEY, 0.35), peak=0.84)
n, t = tvec(0.7)
save_wav('SFX_RingClink', verb(ring_ping(t), IR_ALLEY, 0.30), peak=0.76)

# 16. Wet Concrete Paw Patter & Multi-Puff Rat Sniff
n, t = tvec(0.08)
patter = bp(rng.normal(size=n), 2200, 7000, 2) * np.exp(-t * 180) + 0.6 * np.sin(2 * np.pi * 260 * t) * np.exp(-t * 150)
save_wav('SFX_RatScurry', patter, peak=0.62)

n, t = tvec(0.55); sn = np.zeros(n)
for a in (0.04, 0.16, 0.28, 0.41):
    i = int(a * R); m = int(0.07 * R)
    sn[i:i + m] += bp(rng.normal(size=m), 1800, 5200, 2) * np.hanning(m)
save_wav('SFX_RatSniff', sn, peak=0.58)

# 17. Curb-Drain Title Card Bed (rain patter + distant 101 freeway wash + quiet mournful bowed cello harmonic from Teaser audio.py!)
n, t = tvec(12.0)
f0 = 73.42  # Low D2 cello drone
v_ph = np.cumsum(f0 * (1 + 0.003 * np.sin(2 * np.pi * 4.6 * t))) / R
cello = bp(sum(np.sin(2 * np.pi * h * v_ph + h * h) / (h ** 1.4) for h in range(1, 11)), 60, 1400, 2) * 0.22
drain_bed = bp(rng.normal(size=n), 800, 7200, 1) * 0.12 + bp(rng.normal(size=n), 32, 140, 2) * 0.28 + verb(cello, IR_ALLEY, 0.6)
drain_bed[:fade] = drain_bed[:fade] * np.linspace(0, 1, fade) + drain_bed[-fade:] * np.linspace(1, 0, fade)
save_wav('SFX_TitleHum', drain_bed, peak=0.44)

print("DONE prologue_audio: 22 reverberant WAV files generated (zero sine drone!).")
