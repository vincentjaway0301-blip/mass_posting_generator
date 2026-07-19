import os
import random
from PIL import Image, ImageDraw, ImageFont

CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1350

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUOTES_FILE = os.path.join(BASE_DIR, 'quotes', 'quotes.txt')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output_images')
FONTS_DIR = os.path.join(BASE_DIR, 'fonts')
BACKGROUNDS_DIR = os.path.join(BASE_DIR, 'backgrounds')

FONT_PATH = os.path.join(FONTS_DIR, 'WaitNotes-XGKAa.otf')
FONT_SIZE = 62

def wrap_text(text, font, max_width, draw):
    lines = []
    words = text.split()
    current_line = []

    for word in words:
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

def create_quote_image(quote_text, index):
    bg_files = [f for f in os.listdir(BACKGROUNDS_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    if not bg_files:
        raise FileNotFoundError("No background images found in backgrounds/ folder.")
    bg_path = os.path.join(BACKGROUNDS_DIR, random.choice(bg_files))

    img = Image.open(bg_path).convert("RGB")
    img = img.resize((CANVAS_WIDTH, CANVAS_HEIGHT))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    except Exception as e:
        print(f"Warning: Could not load font at {FONT_PATH}. Using default font.")
        print(type(e).__name__, e)
        font = ImageFont.load_default()

    max_text_width = CANVAS_WIDTH - 600
    lines = wrap_text(quote_text, font, max_text_width, draw)

    line_spacing = FONT_SIZE // 2
    total_text_height = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_height = bbox[3] - bbox[1]
        total_text_height += text_height
    total_text_height += (len(lines) - 1) * line_spacing
    current_y = (CANVAS_HEIGHT - total_text_height) / 2

    margin_right = 500

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_height = bbox[3] - bbox[1]

        x = CANVAS_WIDTH - max_text_width - margin_right

        draw.text((x, current_y), line, fill="white", font=font)
        current_y += text_height + line_spacing

    output_filename = os.path.join(OUTPUT_DIR, f"post_{index:03d}.png")
    img.save(output_filename)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if not os.path.exists(QUOTES_FILE):
        print(f"Quotes file not found: {QUOTES_FILE}")
        return

    print(f"Starting massive generation from {QUOTES_FILE}...")

    with open(QUOTES_FILE, 'r', encoding='utf-8') as f:
        quotes = [line.strip() for line in f.readlines() if line.strip()]

    for index, quote in enumerate(quotes):
        create_quote_image(quote, index + 1)

    print(f"\nSuccessfully generated {len(quotes)} images in {OUTPUT_DIR}!")

if __name__ == "__main__":
    main()