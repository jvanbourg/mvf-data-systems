from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "flyer-assets"
OUTPUT = Path.home() / "Downloads" / "MVF_Data_Systems_Flyer_v5.pdf"
PREVIEW = ASSETS / "MVF_Data_Systems_Flyer_preview.jpg"

W, H = 2550, 3300
WHITE = "#ffffff"
INK = "#1b181f"
VIOLET = "#5b18ee"

ANTONIO_BOLD = ASSETS / "Antonio-Bold.ttf"
HEBREW_FONT = Path("/System/Library/Fonts/SFHebrew.ttf")
HEADSHOT = ROOT / "img" / "marc-fertout.png"

MARGIN = 120


def fnt(path: Path, size: int):
    return ImageFont.truetype(str(path), size)


page = Image.new("RGB", (W, H), WHITE)
draw = ImageDraw.Draw(page)


def text_w(text, font):
    return draw.textlength(text, font=font)


# Large portrait: left column, full height minus bottom brand strip
photo_w, photo_h = 1280, 2920
photo = ImageOps.fit(
    Image.open(HEADSHOT).convert("RGB"),
    (photo_w, photo_h),
    method=Image.Resampling.LANCZOS,
    centering=(0.48, 0.18),
)
photo = ImageOps.grayscale(photo).convert("RGB")
page.paste(photo, (0, 0))
draw.rectangle((photo_w, 0, photo_w + 18, photo_h), fill=VIOLET)

# בס״ד: large, top-right of the page
hebrew = fnt(HEBREW_FONT, 148)
try:
    draw.text((W - MARGIN, 70), 'בס״ד', font=hebrew, fill=INK, anchor="ra", direction="rtl")
except (KeyError, OSError):
    draw.text((W - MARGIN, 70), 'בס״ד'[::-1], font=hebrew, fill=INK, anchor="ra")

# Headlines: two blocs, same size, as large as the column allows
col_x = photo_w + 70
col_w = W - MARGIN - col_x
lines = [
    "YOUR BUSINESS IS",
    "SOLID.",
    "YOUR SYSTEMS",
    "HOLD IT BACK.",
]
size = 160
while size > 24:
    test = fnt(ANTONIO_BOLD, size)
    widest = max(text_w(line, test) for line in lines)
    if widest <= col_w:
        break
    size -= 2
hero = fnt(ANTONIO_BOLD, size)
leading = int(size * 1.08)

y = 280
draw.text((col_x, y), "YOUR BUSINESS IS", font=hero, fill=INK)
y += leading
draw.text((col_x, y), "SOLID.", font=hero, fill=VIOLET)

y += int(leading * 1.55)
draw.text((col_x, y), "YOUR SYSTEMS", font=hero, fill=INK)
y += leading
draw.text((col_x, y), "HOLD IT BACK.", font=hero, fill=VIOLET)
block_bottom = y + int(size * 1.15)

# Large QR centered in the remaining right-column space
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=14, border=2)
qr.add_data("https://mvfdatasystems.com")
qr.make(fit=True)
qr_img = qr.make_image(fill_color=INK, back_color=WHITE).convert("RGB")
gap_top = block_bottom + 80
gap_bottom = photo_h - 60
qr_size = min(col_w, gap_bottom - gap_top)
qr_size = max(400, qr_size)
qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.NEAREST)
qr_x = col_x + (col_w - qr_size) // 2
qr_y = gap_top + (gap_bottom - gap_top - qr_size) // 2
page.paste(qr_img, (qr_x, qr_y))

# Bottom brand strip
draw.rectangle((0, photo_h, W, H), fill=INK)
brand = fnt(ANTONIO_BOLD, 92)
draw.text((MARGIN, photo_h + 95), "MVF DATA SYSTEMS", font=brand, fill=WHITE)
draw.text((MARGIN + text_w("MVF DATA SYSTEMS", brand), photo_h + 95), ".", font=brand, fill=VIOLET)
draw.text((W - MARGIN, photo_h + 128), "MVFDATASYSTEMS.COM", font=fnt(ANTONIO_BOLD, 48), fill=WHITE, anchor="rm")

page.save(PREVIEW, "JPEG", quality=95, subsampling=0, dpi=(300, 300))
page.save(OUTPUT, "PDF", resolution=300.0)
print(OUTPUT)
