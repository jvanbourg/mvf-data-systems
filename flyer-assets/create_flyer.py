from pathlib import Path

import qrcode
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "flyer-assets"
OUTPUT = Path.home() / "Downloads" / "MVF_Data_Systems_Flier_Word.docx"
PREVIEW = ASSETS / "MVF_Data_Systems_Flier.jpg"

W, H = 2550, 3300
WHITE = "#ffffff"
INK = "#1b181f"
VIOLET = "#5b18ee"
MUTED = "#68636d"
LINE = "#d9d5dc"
GREEN = "#25D366"

ANTONIO = ASSETS / "Antonio-Variable.ttf"
BODY_FONT = Path("/System/Library/Fonts/SFNS.ttf")
HEBREW_FONT = Path("/System/Library/Fonts/SFHebrew.ttf")
HEADSHOT = ROOT / "img" / "marc-fertout.png"
WHATSAPP = ASSETS / "whatsapp.png"


def font(path: Path, size: int):
    return ImageFont.truetype(str(path), size=size)


display_120 = font(ANTONIO, 120)
display_108 = font(ANTONIO, 108)
display_82 = font(ANTONIO, 82)
display_58 = font(ANTONIO, 58)
display_47 = font(ANTONIO, 47)
display_40 = font(ANTONIO, 40)
body_38 = font(BODY_FONT, 38)
body_34 = font(BODY_FONT, 34)
body_30 = font(BODY_FONT, 30)
body_bold_34 = font(BODY_FONT, 34)
hebrew_44 = font(HEBREW_FONT, 44)

page = Image.new("RGB", (W, H), WHITE)
draw = ImageDraw.Draw(page)


def text_width(text: str, fnt) -> float:
    return draw.textbbox((0, 0), text, font=fnt)[2]


def mixed_line(x, y, pieces, fnt):
    cursor = x
    for text, color in pieces:
        draw.text((cursor, y), text, font=fnt, fill=color)
        cursor += text_width(text, fnt)


def slanted_text(x, y, text, fnt, color, shear=0.20):
    bbox = fnt.getbbox(text)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    pad = 24
    layer = Image.new(
        "RGBA",
        (text_w + int(text_h * shear) + pad * 2, text_h + pad * 2),
        (0, 0, 0, 0),
    )
    layer_draw = ImageDraw.Draw(layer)
    layer_draw.text((pad - bbox[0], pad - bbox[1]), text, font=fnt, fill=color)
    transformed = layer.transform(
        layer.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * layer.height, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    page.paste(transformed, (int(x), int(y)), transformed)


# Masthead
draw.text((150, 105), "MVF DATA SYSTEMS", font=display_47, fill=INK)
try:
    draw.text(
        (2400, 110),
        'בס״ד',
        font=hebrew_44,
        fill=INK,
        anchor="ra",
        direction="rtl",
    )
except (KeyError, OSError):
    draw.text((2400, 110), 'בס״ד', font=hebrew_44, fill=INK, anchor="ra")
draw.rectangle((150, 190, 2400, 199), fill=VIOLET)

# Headshot with violet offset rule
photo = Image.open(HEADSHOT).convert("RGB")
target_w, target_h = 620, 775
source_ratio = photo.width / photo.height
target_ratio = target_w / target_h
if source_ratio > target_ratio:
    crop_w = int(photo.height * target_ratio)
    left = (photo.width - crop_w) // 2
    photo = photo.crop((left, 0, left + crop_w, photo.height))
else:
    crop_h = int(photo.width / target_ratio)
    top = (photo.height - crop_h) // 2
    photo = photo.crop((0, top, photo.width, top + crop_h))
photo = photo.resize((target_w, target_h), Image.Resampling.LANCZOS)
draw.rectangle((1765, 240, 2405, 1035), outline=VIOLET, width=10)
page.paste(photo, (1775, 250))

# Hero
mixed_line(
    150,
    270,
    [("YOUR BUSINESS IS ", INK), ("SOLID.", VIOLET)],
    display_82,
)
problem_prefix = "YOUR BACK-OFFICE SYSTEMS "
draw.text((150, 395), problem_prefix, font=display_82, fill=INK)
slanted_text(
    150 + text_width(problem_prefix, display_82),
    395,
    "HOLD IT BACK.",
    display_82,
    VIOLET,
)

draw.text((150, 610), "MARC FERTOUT", font=display_40, fill=INK)
draw.text(
    (150, 665),
    "IT & DATA CONSULTING FOR SMALL AND MID-SIZED BUSINESSES",
    font=body_30,
    fill=MUTED,
)
draw.text(
    (150, 710),
    "LOS ANGELES  |  30+ YEARS  |  ENGLISH & FRENCH",
    font=body_30,
    fill=MUTED,
)

# Services
draw.line((150, 1135, 2400, 1135), fill=LINE, width=4)
draw.text((150, 1190), "WHAT I STREAMLINE", font=display_82, fill=INK)

services = [
    ("01", "DASHBOARDS & OPERATIONAL REPORTING", "RELIABLE, REAL-TIME VISIBILITY"),
    ("02", "COST & PROFITABILITY ANALYSIS", "BETTER PRICING AND MARGINS"),
    ("03", "INVENTORY & ASSET RECONCILIATION", "ACCURATE FINANCIAL CONTROL"),
    ("04", "CASH FLOW & FORECASTING", "EARLIER, STRONGER PLANNING"),
    ("05", "INTERCOMPANY ANALYSIS", "TRANSPARENCY AND COMPLIANCE"),
    ("06", "CONTRACT & RISK ANALYSIS", "STRONGER COMMERCIAL DECISIONS"),
    ("07", "MANAGEMENT DECISION SUPPORT", "FASTER, DATA-DRIVEN ACTION"),
]

row_top = 1315
row_h = 125
for i, (number, service, outcome) in enumerate(services):
    y = row_top + i * row_h
    draw.line((150, y, 2400, y), fill=LINE, width=3)
    draw.text((165, y + 34), number, font=display_40, fill=VIOLET)
    draw.text((275, y + 29), service, font=display_47, fill=INK)
    draw.text((1510, y + 39), outcome, font=body_30, fill=MUTED)
draw.line(
    (150, row_top + len(services) * row_h, 2400, row_top + len(services) * row_h),
    fill=LINE,
    width=3,
)

# Call to action
cta_y = 2290
cta_left = 240
draw.rectangle((150, cta_y, 2400, 3150), outline=VIOLET, width=10)
draw.rectangle((150, cta_y, 175, 3150), fill=VIOLET)
draw.text((cta_left, cta_y + 80), "LET'S CLEAN IT UP.", font=display_108, fill=INK)
draw.text(
    (cta_left, cta_y + 220),
    "Your first consultation is free.",
    font=body_38,
    fill=MUTED,
)
draw.text(
    (cta_left, cta_y + 305),
    "Clear reporting. Reliable systems. Better decisions.",
    font=body_34,
    fill=INK,
)

# WhatsApp contact
wa = Image.open(WHATSAPP).convert("RGBA")
wa = wa.resize((92, 92), Image.Resampling.LANCZOS)
page.paste(wa, (cta_left, cta_y + 440), wa)
draw.text((cta_left + 115, cta_y + 439), "(818) 693-7944", font=display_58, fill=INK)
draw.text((cta_left + 115, cta_y + 505), "CALL OR WHATSAPP", font=body_30, fill=MUTED)

# QR code
qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=14,
    border=4,
)
qr.add_data("https://mvfdatasystems.com")
qr.make(fit=True)
qr_img = qr.make_image(fill_color=INK, back_color=WHITE).convert("RGB")
qr_img = qr_img.resize((430, 430), Image.Resampling.NEAREST)
qr_x, qr_y = 1860, cta_y + 120
page.paste(qr_img, (qr_x, qr_y))
draw.text(
    (qr_x + 215, qr_y + 450),
    "SCAN TO VISIT",
    font=display_40,
    fill=VIOLET,
    anchor="ma",
)

draw.text((cta_left, cta_y + 690), "MVFDATASYSTEMS.COM", font=display_47, fill=VIOLET)
draw.text(
    (cta_left, cta_y + 755),
    "Los Angeles, California",
    font=body_30,
    fill=MUTED,
)

page.save(PREVIEW, format="JPEG", dpi=(300, 300), quality=95, subsampling=0)

# Place the print-ready artwork on a single US Letter page.
doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.5)
section.bottom_margin = Inches(0.5)
section.left_margin = Inches(0.5)
section.right_margin = Inches(0.5)
section.header_distance = Inches(0)
section.footer_distance = Inches(0)

normal = doc.styles["Normal"]
normal.font.name = "Antonio"
normal.font.size = Pt(1)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)

paragraph = doc.add_paragraph()
paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
paragraph.paragraph_format.space_before = Pt(0)
paragraph.paragraph_format.space_after = Pt(0)
paragraph.paragraph_format.line_spacing = Pt(1)
run = paragraph.add_run()
run.add_picture(str(PREVIEW), width=Inches(7.5), height=Inches(9.70))

doc.save(OUTPUT)
print(OUTPUT)
