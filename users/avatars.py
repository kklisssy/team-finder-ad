from io import BytesIO
from random import choice
from uuid import uuid4

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import AVATAR_BACKGROUND_COLORS, AVATAR_FONT_SIZE, AVATAR_SIZE


def load_avatar_font():
    for font_name in ("DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(font_name, size=AVATAR_FONT_SIZE)
        except OSError:
            continue
    return ImageFont.load_default(size=AVATAR_FONT_SIZE)


def generate_avatar(name):
    image = Image.new("RGB", (AVATAR_SIZE, AVATAR_SIZE), choice(AVATAR_BACKGROUND_COLORS))
    draw = ImageDraw.Draw(image)
    font = load_avatar_font()
    center = AVATAR_SIZE // 2
    draw.text(
        (center, center),
        name.strip()[:1].upper() or "?",
        font=font,
        fill="#293241",
        anchor="mm",
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"avatar_{uuid4().hex}.png")
