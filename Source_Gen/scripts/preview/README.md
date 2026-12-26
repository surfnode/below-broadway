# 2:30 gameplay preview
1. `capture.sh <take> <dir>` records a take from `takes.py` (pictures, 1080p48). At most 3 at once.
2. `BB_DRY=sound capture.sh <take> <snddir>` records its sound (runs repeat exactly).
3. `score.py <teaser root> <snddir> <work>/mix.wav`, then `edit.py <teaser root> <dir> <work>/mix.wav <out.mp4>` (run both with the teaser project's `.venv`).

The cut list is `edl.py`. `BB_DRY=1` tests a take's moves in about 10 s without graphics.
