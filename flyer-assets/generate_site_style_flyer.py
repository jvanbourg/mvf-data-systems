from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "flyer-assets"
OUTPUT = Path.home() / "Downloads" / "MVF_Data_Systems_Flyer_v4.pdf"
PREVIEW = ASSETS / "MVF_Data_Systems_Flyer_preview.jpg"

# US Letter at 300 DPI
W, H = 2550, 3300
CREAM = "#f4f1ea"
INK = "#1b181f"
VIOLET = "#5b18ee"
MUTED = "#6d6875"
LINE = "#d8d3c8"
WHITE = "#ffffff"
FOOTER_SOFT = "#a8a2b0"

ANTONIO_BOLD = ASSETS / "Antonio-Bold.ttf"
ANTONIO_REGULAR = ASSETS / "Antonio-Regular.ttf"
INTER = ASSETS / "Inter-Regular.ttf"
INTER_BOLD = ASSETS / "Inter-Bold.ttf"
HEBREW_FONT = Path("/System/Library/Fonts/SFHebrew.ttf")
HEADSHOT = ROOT / "img" / "marc-fertout.png"

MARGIN = 150
RIGHT_EDGE = W - MARGIN


def font(path: Path, size: int):
    return ImageFont.truetype(str(path), size)


page = Image.new("RGB", (W, H), WHITE)
draw = ImageDraw.Draw(page)


def text_w(text, fnt):
    return draw.textlength(text, font=fnt)


def fit_display(text, target_width, start=220):
    """Largest Antonio-Bold size whose rendered text fits target_width."""
    size = start
    while size > 12:
        fnt = font(ANTONIO_BOLD, size)
        if text_w(text, fnt) <= target_width:
            return fnt, size
        size -= 2
    return font(ANTONIO_BOLD, 12), 12


def draw_inline(x, y, pieces, fnt):
    for text, color in pieces:
        draw.text((x, y), text, font=fnt, fill=color)
        x += text_w(text, fnt)
    return x


def slanted_text(x, y, text, fnt, color, shear=0.14):
    bbox = fnt.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 24
    layer = Image.new("RGBA", (tw + int(th * shear) + pad * 2, th + pad * 2))
    layer_draw = ImageDraw.Draw(layer)
    layer_draw.text((pad - bbox[0], pad - bbox[1]), text, font=fnt, fill=color)
    layer = layer.transform(
        layer.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * layer.height, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    # bbox offset: text starts at pad within layer; paste so glyph top aligns with cap top
    page.paste(layer, (int(x) - pad, int(y) + bbox[1] - pad), layer)


# --- Top right of the page: בס"ד ---
hebrew = font(HEBREW_FONT, 48)
try:
    draw.text((RIGHT_EDGE, 55), 'בס״ד', font=hebrew, fill=INK, anchor="ra", direction="rtl")
except (KeyError, OSError):
    draw.text((RIGHT_EDGE, 55), 'בס״ד'[::-1], font=hebrew, fill=INK, anchor="ra")

# --- Hero: exactly like the site, both lines the same size, second line spanning the full width ---
line1 = [("YOUR BUSINESS IS ", INK), ("SOLID.", VIOLET)]
line2_prefix = "YOUR BACK-OFFICE SYSTEMS "
line2_slant = "HOLD IT BACK."
hero_font, hero_size = fit_display(line2_prefix + line2_slant + " ", RIGHT_EDGE - MARGIN)

hero_y = 120
draw_inline(MARGIN, hero_y, line1, hero_font)
line2_y = hero_y + int(hero_size * 1.12)
draw.text((MARGIN, line2_y), line2_prefix, font=hero_font, fill=INK)
slanted_text(MARGIN + text_w(line2_prefix, hero_font), line2_y, line2_slant, hero_font, VIOLET)

intro_y = line2_y + int(hero_size * 1.12) + 55
intro = font(INTER, 52)
draw.multiline_text(
    (MARGIN + 5, intro_y),
    "I'm Marc Fertout. I streamline reporting, dashboards, data, and\n"
    "back-office systems for small and mid-sized businesses in Los Angeles.",
    font=intro,
    fill=INK,
    spacing=26,
)

# --- Services: the homepage numbered list, enlarged for print ---
section_y = 765
draw.text((MARGIN, section_y + 80), "HOW I STREAMLINE YOUR OPERATIONS", font=font(ANTONIO_BOLD, 104), fill=INK)

services = [
    ("01", "Dashboards and operational reporting", "Reliable, real-time visibility into finance & operations"),
    ("02", "Cost and profitability analysis", "Optimized pricing and margins"),
    ("03", "Inventory and asset reconciliation", "Accurate financial control"),
    ("04", "Cash flow and forecasting", "Improved planning and liquidity"),
    ("05", "Intercompany analysis", "Financial transparency and compliance"),
    ("06", "Contract analysis and risk assessment", "Stronger commercial decisions"),
    ("07", "Management decision support", "Faster, data-driven strategic decisions"),
]

num_font = font(ANTONIO_BOLD, 56)
service_font = font(INTER_BOLD, 48)
outcome_font = font(INTER, 38)

list_top = section_y + 250
row_h = 200
for i, (number, service, outcome) in enumerate(services):
    y = list_top + i * row_h
    draw.line((MARGIN, y, RIGHT_EDGE, y), fill=LINE, width=3)
    draw.text((MARGIN + 15, y + 58), number, font=num_font, fill=VIOLET)
    draw.text((MARGIN + 225, y + 62), service, font=service_font, fill=INK)
    draw.text((1430, y + 72), outcome, font=outcome_font, fill=MUTED)
draw.line((MARGIN, list_top + len(services) * row_h, RIGHT_EDGE, list_top + len(services) * row_h), fill=LINE, width=3)

# --- Footer: dark site-style block, left-justified, with contact and QR ---
footer_y = 2640
draw.rectangle((0, footer_y, W, H), fill=INK)

brand_font = font(ANTONIO_BOLD, 104)
brand_text = "MVF DATA SYSTEMS"
draw.text((MARGIN, footer_y + 70), brand_text, font=brand_font, fill=CREAM)
draw.text((MARGIN + text_w(brand_text, brand_font), footer_y + 70), ".", font=brand_font, fill=VIOLET)

draw.text((MARGIN + 5, footer_y + 225), "Clear reporting. Reliable systems. Better decisions.", font=font(ANTONIO_REGULAR, 44), fill=FOOTER_SOFT)
draw.text((MARGIN + 5, footer_y + 310), "WHATSAPP  •  (818) 693-7944", font=font(ANTONIO_BOLD, 50), fill=CREAM)
draw.text((MARGIN + 5, footer_y + 390), "MARC.FERTOUT@MVFDATASYSTEMS.COM", font=font(ANTONIO_BOLD, 50), fill=VIOLET)
draw.text((MARGIN + 5, footer_y + 500), "FREE 30-MINUTE CONSULTATION INCLUDED", font=font(ANTONIO_BOLD, 58), fill=CREAM)

# --- Portrait with בס"ד, centered between the text block and the QR code ---
photo_h = 505
photo_w = int(photo_h * 0.875)
photo = ImageOps.fit(
    Image.open(HEADSHOT).convert("RGB"),
    (photo_w, photo_h),
    method=Image.Resampling.LANCZOS,
    centering=(0.5, 0.2),
)
photo = ImageOps.grayscale(photo).convert("RGB")
text_block_right = MARGIN + 5 + text_w("MARC.FERTOUT@MVFDATASYSTEMS.COM", font(ANTONIO_BOLD, 50))
qr_left = RIGHT_EDGE - 400
photo_x = int((text_block_right + qr_left) / 2 - photo_w / 2)
photo_y = footer_y + (H - footer_y - photo_h) // 2
page.paste(photo, (photo_x, photo_y))

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=3)
qr.add_data("https://mvfdatasystems.com")
qr.make(fit=True)
qr_image = qr.make_image(fill_color=INK, back_color=WHITE).convert("RGB")
qr_image = qr_image.resize((400, 400), Image.Resampling.NEAREST)
qr_x, qr_y = RIGHT_EDGE - 400, footer_y + 95
page.paste(qr_image, (qr_x, qr_y))
draw.text((qr_x + 200, qr_y + 430), "MVFDATASYSTEMS.COM", font=font(ANTONIO_BOLD, 44), fill=CREAM, anchor="ma")

page.save(PREVIEW, "JPEG", quality=95, subsampling=0, dpi=(300, 300))
page.save(OUTPUT, "PDF", resolution=300.0)
print(OUTPUT)
