# Posting — Video/Image composition tools

Small project that generates images/videos using local assets and scripts in `scripts/`.

## Requirements
- Python 3.8+
- Install Python dependencies:

```
pip install -r requirements.txt
```

- External dependency: FFmpeg is required by `moviepy` for video processing. Ensure `ffmpeg` is installed and available on your `PATH`.

## Quick usage
- Generate posts/images: `python scripts/post.py`
- Process or create videos: `python scripts/video.py`

Outputs are written to `output_images/` and `output_videos/` by default.

## Project layout
- `scripts/` — main runnable scripts (`post.py`, `video.py`)
- `backgrounds/`, `background_videos/` — source assets
- `quotes/` — text inputs
- `output_images/`, `output_videos/` — generated outputs

## Notes
- Consider pinning versions in `requirements.txt` for reproducible installs.
- If you want, I can add a sample command to package and run in a virtual environment.
