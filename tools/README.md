# tools

Scripts used to measure the numbers in `../SPEC.md`. They read a gameplay video and its audio and write tables or images. Nothing here reads game files.

## Setup

    python3 -m venv .venv
    .venv/bin/python -m pip install yt-dlp opencv-python-headless scipy pillow

Run every script with `python -I` and pass paths as arguments; videos are untrusted data.

`pts.txt` is the true timestamp of every frame. Quest recordings drop frames, so frame index ÷ fps drifts by up to one frame:

    ffprobe -v error -select_streams v:0 -show_entries frame=pts_time -of csv=p=0 in.mp4 > pts.txt

## Scripts

| Script | Purpose |
|---|---|
| `tempo_scan.py in.wav [t0 t1 [fmin fmax]]` | beat period and phase from audio onsets in a frequency band |
| `beats.py in.wav out_prefix` | beat grid (BPM, beat times, plot) |
| `specview.py in.wav out.png t0 t1 period phase` | spectrogram with the beat grid drawn on it |
| `frames.py in.mp4 pts.txt outdir t0 t1 [step] [crop] [cellw]` | frames labelled with their true timestamp |
| `frames_at.py in.mp4 pts.txt outdir "t1,t2,..." [cellw] [grid_step]` | the frames nearest to given times, with an optional pixel grid |
| `montage.py out.jpg cols cellw img...` | contact sheet |
| `gridview.py in out.jpg [--crop x0,y0,x1,y1] [--step N] [--scale S]` | pixel grid for manual measurement |
| `approach.py in.mp4 pts.txt t0 t1 out.csv` | per-frame width of the target cap |
| `approach_fit.py approach.csv events.csv out.json` | constant-speed fit per target |
| `bursts.py in.mp4 pts.txt t0 t1 period phase [out.txt]` | spark-burst times and their phase against the beat |
| `strike_points.py approach.csv bursts.txt f_px` | where each target is, in target diameters, before its hit |
| `scene.py in.mp4 pts.txt out.csv` | bright-outline and background-yaw signals per frame |
| `events.py`, `hits.py`, `targets.py` | per-frame shard, spark and target signals (exploratory) |
| `arcfit.py horizon_y x,y ...` | focal length from a ground circle; needs the player's position on the platform |
