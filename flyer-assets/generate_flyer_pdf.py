from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "flyer-assets"
OUTPUT = Path.home() / "Downloads" / "MVF_Data_Systems_Flyer.pdf"
PREVIEW = ASSETS / "MVF_Data_Systems_Flyer_preview.jpg"

# US Letter at 300 DPI
W, H = 2550, 3300
CREAM = "#f6f3ed"
INK = "#201d23"
VIOLET = "#5d19f0"
MUTED = "#6d6872"
LINE = "#d8d3db"
WHITE = "#ffffff"

DISPLAY = Path("/System/Library/Fonts/Supplemental/Impact.ttf")
BODY = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
BODY_BOLD = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
HEADSHOT = ROOT / "img" / "marc-fertout.png"


def fnt(path: Path, size: int):
    return ImageFont.truetype(str(path), size)


display_55 = fnt(DISPLAY, 55)
display_72 = fnt(DISPLAY, 72)
display_100 = fnt(DISPLAY, 100)
display_142 = fnt(DISPLAY, 142)
display_180 = fnt(DISPLAY, 180)
body_28 = fnt(BODY, 28)
body_32 = fnt(BODY, 32)
body_38 = fnt(BODY, 38)
body_bold_28 = fnt(BODY_BOLD, 28)
body_bold_32 = fnt(BODY_BOLD, 32)
body_bold_38 = fnt(BODY_BOLD, 38)

page = Image.new("RGB", (W, H), CREAM)
draw = ImageDraw.Draw(page)


def text_width(text, font):
    return draw.textbbox((0, 0), text, font=font)[2]


def draw_right(x, y, text, font, fill):
    draw.text((x, y), text, font=font, fill=fill, anchor="ra")


def crop_cover(image, size):
    return ImageOps.fit(image, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.25))


# Header
draw.text((150, 105), "MVF DATA SYSTEMS", font=display_55, fill=INK)
draw_right(2400, 113, "LOS ANGELES  •  IT & DATA CONSULTING", body_bold_28, VIOLET)
draw.rectangle((150, 205, 2400, 215), fill=VIOLET)

# Hero
draw.text((150, 310), "YOUR BUSINESS IS", font=display_100, fill=INK)
draw.text((150, 425), "SOLID.", font=display_180, fill=VIOLET)
draw.text((150, 625), "YOUR SYSTEMS", font=display_100, fill=INK)
draw.text((150, 740), "SHOULD BE TOO.", font=display_100, fill=INK)
draw.text(
    (155, 875),
    "I streamline the reporting, data, and back-office systems\nthat help small and mid-sized businesses make better decisions.",
    font=body_38,
    fill=MUTED,
    spacing=12,
)

# Portrait
photo = crop_cover(Image.open(HEADSHOT).convert("RGB"), (650, 820))
photo = ImageOps.grayscale(photo).convert("RGB")
photo_x, photo_y = 1680, 310
draw.rectangle((photo_x - 15, photo_y - 15, photo_x + 665, photo_y + 835), fill=VIOLET)
draw.rectangle((photo_x - 5, photo_y - 5, photo_x + 655, photo_y + 825), fill=CREAM)
page.paste(photo, (photo_x, photo_y))
draw.text((photo_x, 1170), "MARC FERTOUT", font=display_55, fill=INK)
draw.text((photo_x, 1240), "FOUNDER & PRINCIPAL CONSULTANT", font=body_bold_28, fill=VIOLET)

# Services heading
draw.line((150, 1365, 2400, 1365), fill=LINE, width=4)
draw.text((150, 1435), "HOW I STREAMLINE", font=display_100, fill=INK)
draw.text((150, 1545), "YOUR OPERATIONS.", font=display_100, fill=VIOLET)

services = [
    ("01", "DASHBOARDS & OPERATIONAL REPORTING", "Reliable, real-time visibility into finance & operations"),
    ("02", "COST & PROFITABILITY ANALYSIS", "Optimized pricing and margins"),
    ("03", "INVENTORY & ASSET RECONCILIATION", "Accurate financial control"),
    ("04", "CASH FLOW & FORECASTING", "Improved planning and liquidity"),
    ("05", "INTERCOMPANY ANALYSIS", "Financial transparency and compliance"),
    ("06", "CONTRACT ANALYSIS & RISK ASSESSMENT", "Stronger commercial decisions"),
    ("07", "MANAGEMENT DECISION SUPPORT", "Faster, data-driven strategic decisions"),
]

row_top = 1715
row_height = 122
for index, (number, service, outcome) in enumerate(services):
    y = row_top + index * row_height
    if index % 2:
        draw.rectangle((150, y, 2400, y + row_height), fill="#efebe3")
    draw.line((150, y, 2400, y), fill=LINE, width=2)
    draw.text((175, y + 31), number, font=display_55, fill=VIOLET)
    draw.text((330, y + 25), service, font=body_bold_38, fill=INK)
    draw.text((330, y + 76), outcome, font=body_32, fill=MUTED)
draw.line((150, row_top + len(services) * row_height, 2400, row_top + len(services) * row_height), fill=LINE, width=2)

# Call to action
cta_y = 2635
draw.rectangle((0, cta_y, W, H), fill=VIOLET)
draw.text((150, cta_y + 95), "LET'S MAKE THE", font=display_100, fill=WHITE)
draw.text((150, cta_y + 205), "NUMBERS WORK.", font=display_100, fill=WHITE)
draw.text((155, cta_y + 350), "Your first consultation is free.", font=body_38, fill=WHITE)
draw.text((155, cta_y + 425), "(818) 693-7944  •  marc.fertout@mvfdatasystems.com", font=body_bold_32, fill=WHITE)
draw.text((155, cta_y + 485), "MVFDATASYSTEMS.COM", font=display_55, fill=CREAM)

qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=12,
    border=3,
)
qr.add_data("https://mvfdatasystems.com")
qr.make(fit=True)
qr_image = qr.make_image(fill_color=INK, back_color=WHITE).convert("RGB")
qr_image = qr_image.resize((350, 350), Image.Resampling.NEAREST)
qr_x, qr_y = 1980, cta_y + 84
page.paste(qr_image, (qr_x, qr_y))
draw.text((qr_x + 175, qr_y + 370), "SCAN TO VISIT", font=body_bold_28, fill=WHITE, anchor="ma")

page.save(PREVIEW, "JPEG", quality=95, subsampling=0, dpi=(300, 300))
page.save(OUTPUT, "PDF", resolution=300.0)
print(OUTPUT)
