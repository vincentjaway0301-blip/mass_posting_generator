import os
import numpy as np
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from moviepy import VideoFileClip, ImageClip, CompositeVideoClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont
import unicodedata

CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1350
TEXT_CANVAS_WIDTH = 800   

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_VIDEOS = os.path.join(BASE_DIR, 'output_videos')
BACKGROUND_VIDEOS_DIR = os.path.join(BASE_DIR, 'background_videos')
QUOTES_FILE = os.path.join(BASE_DIR, 'quotes', 'quotes1.txt') 
FONTS_DIR = os.path.join(BASE_DIR, 'fonts')

FONT_PATH = os.path.join(FONTS_DIR, 'WaitNotes-XGKAa.otf')  # ensure extension
FONT_SIZE = CANVAS_HEIGHT // 25
DURATION = 60  
FPS = 24      

def normalize_text(text):
    replacements = {
        "’": "'", "‘": "'", "“": '"', "”": '"',
        "—": "-", "–": "-", "…": "...",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return unicodedata.normalize("NFKC", text)

def wrap_text(text, font, max_width, draw):
    lines, current_line = [], []
    for word in text.split():
        current_line.append(word)
        line_w = font.getlength(" ".join(current_line))
        if line_w > max_width:
            if len(current_line) == 1:
                lines.append(current_line[0])
                current_line = []
            else:
                current_line.pop()
                lines.append(" ".join(current_line))
                current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def create_quote_video(quote_text, index, bg_files, quotes_total):
    if len(bg_files) == 0:
        raise ValueError("No background videos found.")

    quotes_per_bg = quotes_total // len(bg_files) 
    bg_file = bg_files[(index - 1) % len(bg_files)]
    bg_path = os.path.join(BACKGROUND_VIDEOS_DIR, bg_file)

    bg_clip = VideoFileClip(bg_path)
    # Use slicing for moviepy 2.2.1
    if bg_clip.duration > DURATION:
        bg_clip = bg_clip[0:DURATION]
    else:
        # Loop video to match duration
        num_loops = int(np.ceil(DURATION / bg_clip.duration))
        clips = [bg_clip for _ in range(num_loops)]
        bg_clip = concatenate_videoclips(clips)
        bg_clip = bg_clip[0:DURATION]

    text_img = Image.new('RGBA', (TEXT_CANVAS_WIDTH, CANVAS_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(text_img)
    try:
        font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    except IOError:
        font = ImageFont.load_default()

    quote_text = normalize_text(quote_text)
    max_text_width = TEXT_CANVAS_WIDTH - 50  
    lines = wrap_text(quote_text, font, max_text_width, draw)

    line_spacing = FONT_SIZE // 2
    total_text_height = sum(draw.textbbox((0, 0), line, font=font)[3] -
                            draw.textbbox((0, 0), line, font=font)[1] for line in lines)
    total_text_height += (len(lines) - 1) * line_spacing
    current_y = (CANVAS_HEIGHT - total_text_height) / 2

    # Left‑aligned text inside narrow canvas
    for line in lines:
        line = normalize_text(line)
        bbox = draw.textbbox((0, 0), line, font=font)
        text_height = bbox[3] - bbox[1]
        draw.text((0, current_y), line, fill="white", font=font)  # x=0 for left align
        current_y += text_height + line_spacing

    text_array = np.array(text_img)
    text_clip = ImageClip(text_array).with_duration(DURATION)
    text_clip = text_clip.with_position(("center", "center"))

    bg_resized = bg_clip.resized(height=CANVAS_HEIGHT).with_position(("center", "center"))
    final_clip = CompositeVideoClip(
        [bg_resized.with_duration(DURATION), text_clip.with_duration(DURATION)],
        size=(CANVAS_WIDTH, CANVAS_HEIGHT)
    )

    if bg_clip.audio is not None:
        final_clip = final_clip.with_audio(bg_clip.audio)

    output_filename = os.path.join(OUTPUT_VIDEOS, f"quote_video_{index:03d}.mp4")
    try:
        final_clip.write_videofile(
            output_filename,
            fps=FPS,
            codec="libx264",
            ffmpeg_params=["-crf", "18"],
            audio=True
        )
    finally:
        # Clean up resources to prevent memory leaks
        if hasattr(text_clip, 'close'):
            text_clip.close()
        if hasattr(bg_resized, 'close'):
            bg_resized.close()
        if hasattr(final_clip, 'close'):
            final_clip.close()
        if hasattr(bg_clip, 'close'):
            bg_clip.close()


def main():
    os.makedirs(OUTPUT_VIDEOS, exist_ok=True)

    if not os.path.exists(QUOTES_FILE):
        print(f"Quotes file not found: {QUOTES_FILE}")
        return

    bg_files = [f for f in os.listdir(BACKGROUND_VIDEOS_DIR)
                if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
    if not bg_files:
        print("No background videos found.")
        return

    with open(QUOTES_FILE, 'r', encoding='utf-8') as f:
        quotes = [line.strip() for line in f if line.strip()]

    if not quotes:
        print("No quotes found.")
        return

    print(f"Starting generation of {len(quotes)} videos...")

    cores = multiprocessing.cpu_count()  
    print(f"Using {cores} parallel workers for rendering...")

    with ProcessPoolExecutor(max_workers=cores) as executor:
        futures = []
        for idx, quote in enumerate(quotes, start=1):
            futures.append(executor.submit(create_quote_video, quote, idx, bg_files, len(quotes)))
        
        # Handle results with proper error handling
        completed = 0
        failed = 0
        for idx, future in enumerate(futures, start=1):
            try:
                future.result()
                completed += 1
            except Exception as e:
                failed += 1
                print(f"Error generating video {idx}: {str(e)}")

    print(f"\nGeneration complete!")
    print(f"Successfully generated: {completed} videos")
    if failed > 0:
        print(f"Failed: {failed} videos")
    print(f"Output location: {OUTPUT_VIDEOS}")


if __name__ == "__main__":
    main()
