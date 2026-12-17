from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import textwrap


def create_cover(title: str, author: str, output_path: str | Path) -> Path:
    """Create a simple typographic placeholder cover; replace with a designer-approved cover."""
    width, height = 1600, 2560
    image = Image.new("RGB", (width, height), "#F4A261")
    draw = ImageDraw.Draw(image)
    margin = 150
    draw.rounded_rectangle((90, 90, width - 90, height - 90), radius=35, outline="#222222", width=8)

    try:
        title_font = ImageFont.truetype("DejaVuSans-Bold.ttf", 112)
        author_font = ImageFont.truetype("DejaVuSans.ttf", 58)
        small_font = ImageFont.truetype("DejaVuSans.ttf", 36)
    except OSError:
        title_font = author_font = small_font = ImageFont.load_default()

    draw.text((margin, 300), "A NONFICTION BOOK", font=small_font, fill="#222222")
    y = 650
    for line in textwrap.wrap(title, width=18):
        draw.text((margin, y), line, font=title_font, fill="#171717")
        y += 145
    draw.line((margin, height - 520, width - margin, height - 520), fill="#222222", width=5)
    draw.text((margin, height - 440), author, font=author_font, fill="#222222")
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "JPEG", quality=92, optimize=True)
    return path
