from io import BytesIO
from random import choice
from uuid import uuid4

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont


BACKGROUND_COLORS = ("#d5e4f2", "#e0ead8", "#f0e2d4", "#e7dff0")


def load_avatar_font():
    for font_name in ("DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(font_name, size=96)
        except OSError:
            continue
    return ImageFont.load_default(size=96)


def generate_avatar(name):
    image = Image.new("RGB", (192, 192), choice(BACKGROUND_COLORS))
    draw = ImageDraw.Draw(image)
    font = load_avatar_font()
    draw.text(
        (96, 96),
        name.strip()[:1].upper() or "?",
        font=font,
        fill="#293241",
        anchor="mm",
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"avatar_{uuid4().hex}.png")
