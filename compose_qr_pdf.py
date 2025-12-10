#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import re

# === CONFIG ===
BACKGROUND = Path("plantilla.png")    # PNG base (sin QR)
QR_FOLDER  = Path("qrs")              # carpeta con qr_035.png, qr_036.png, ...
OUTPUT_DIR = Path("salida")           # carpeta salida para PNGs
OUTPUT_PDF = Path("salida/fichas_qr.pdf")

# Marco del QR en pixeles
QR_X, QR_Y, QR_W, QR_H = 2225, 4457, 450, 450

# Texto
FONT_PATH = None  # Ruta a .ttf opcional (ej: "arial.ttf")
FONT_SIZE = 48
TEXT_OFFSET = 10   # espacio entre QR y texto
TEXT_POSITION = "below"  # "below" (debajo del QR) o "above"
TEXT_COLOR = (255, 255, 255)   # texto blanco, borde negro
STROKE_WIDTH = 2
STROKE_COLOR = (0, 0, 0)
# =================

QR_REGEX = re.compile(r"qr_(\d+)\.png$", re.IGNORECASE)


def fit_into_box(img: Image.Image, box_w: int, box_h: int) -> Image.Image:
    """Redimensiona manteniendo proporcion para que entre en el cuadro."""
    w, h = img.size
    scale = min(box_w / w, box_h / h)
    new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
    return img.resize(new_size, Image.LANCZOS)


def iter_qr_files(folder: Path):
    files = [p for p in folder.glob("*.png")]

    def key(p: Path):
        m = QR_REGEX.search(p.name)
        return int(m.group(1)) if m else p.name.lower()
    return sorted(files, key=key)


def draw_text(canvas: Image.Image, sucursal: str, qr_box: tuple[int, int, int, int]):
    """Dibuja texto centrado debajo o arriba del QR con contorno."""
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(FONT_PATH if FONT_PATH else "arial.ttf", FONT_SIZE)
    except Exception:
        font = ImageFont.load_default()

    text = f"Sucursal {sucursal}"

    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
    except AttributeError:
        text_w, text_h = font.getsize(text)

    qr_x, qr_y, qr_w, qr_h = qr_box

    if TEXT_POSITION == "below":
        text_x = qr_x + (qr_w - text_w) // 2
        text_y = qr_y + qr_h + TEXT_OFFSET
    else:  # above
        text_x = qr_x + (qr_w - text_w) // 2
        text_y = qr_y - text_h - TEXT_OFFSET

    draw.text(
        (text_x, text_y),
        text,
        font=font,
        fill=TEXT_COLOR,
        stroke_width=STROKE_WIDTH,
        stroke_fill=STROKE_COLOR,
    )


def main():
    if not BACKGROUND.exists():
        raise SystemExit(f"No existe {BACKGROUND.resolve()}")
    if not QR_FOLDER.exists():
        raise SystemExit(f"No existe carpeta de QRs: {QR_FOLDER.resolve()}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    bg = Image.open(BACKGROUND).convert("RGB")
    pages = []

    for qr_path in iter_qr_files(QR_FOLDER):
        qr = Image.open(qr_path).convert("RGBA")
        qr_fit = fit_into_box(qr, QR_W, QR_H)

        paste_x = QR_X + (QR_W - qr_fit.width) // 2
        paste_y = QR_Y + (QR_H - qr_fit.height) // 2

        canvas = bg.copy()
        canvas.paste(qr_fit, (paste_x, paste_y), qr_fit)

        m = QR_REGEX.search(qr_path.name)
        suc = m.group(1) if m else qr_path.stem

        draw_text(canvas, suc, (QR_X, QR_Y, QR_W, QR_H))

        out_png = OUTPUT_DIR / f"final_{qr_path.name}"
        canvas.save(out_png)
        pages.append(canvas)

        print(f"- {qr_path.name} -> {out_png.name}")

    if not pages:
        raise SystemExit(f"No encontre PNGs en {QR_FOLDER.resolve()}")

    first, rest = pages[0], pages[1:]
    first.save(OUTPUT_PDF, save_all=True, append_images=rest)
    print(f"\nPDF generado: {OUTPUT_PDF.resolve()}")


if __name__ == "__main__":
    main()
