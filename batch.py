#!/usr/bin/env python3
# Genera QRs de WhatsApp a partir de un JSON {sucursal: telefono}
import re
import json
import argparse
from pathlib import Path
from urllib.parse import quote_plus

try:
    import qrcode
    from qrcode.image.pil import PilImage  # fuerza uso de PIL
except Exception as exc:
    raise SystemExit(
        "No se pudo importar qrcode/Pillow. Instala con:\n"
        "  pip install --upgrade pillow qrcode[pil]\n"
        f"Detalle: {exc}"
    )


def digits_only(text: str) -> str:
    """Quita todo lo que no sea numero."""
    return re.sub(r"\D+", "", text)


def normalize_ar(phone: str, country: str, ar_mobile: bool) -> str:
    """Normaliza telefono (Argentina opcional 549 quitando 0/15)."""
    n = digits_only(phone)
    if n.startswith("0"):
        n = n[1:]
    if country != "54":
        return country + n
    if ar_mobile:
        if not n.startswith("9"):
            n = "9" + n
        n = re.sub(r"^9(0)?", "9", n)
        n = re.sub(r"^(9\d{2,4})15", r"\1", n)
        return "54" + n
    return "54" + n


def build_wa_link(phone_norm: str, text: str) -> str:
    return f"https://wa.me/{phone_norm}?text={quote_plus(text)}"


def make_qr(data: str, outfile: Path) -> Path:
    img = qrcode.make(data, image_factory=PilImage)
    outfile.parent.mkdir(parents=True, exist_ok=True)
    img.save(outfile)
    if not outfile.exists() or outfile.stat().st_size == 0:
        raise IOError(f"No se pudo guardar el PNG en {outfile}")
    return outfile.resolve()


def load_phones(json_path: Path) -> dict:
    if not json_path.exists():
        raise FileNotFoundError(f"No existe el JSON: {json_path.resolve()}")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def process_one(suc: str, raw_phone: str, text: str, outdir: Path, country: str, ar_mobile: bool):
    phone_norm = normalize_ar(raw_phone, country=country, ar_mobile=ar_mobile)
    if not phone_norm:
        raise ValueError(f"Telefono vacio para sucursal {suc}")
    url = build_wa_link(phone_norm, text)
    outpath = outdir / f"qr_{suc}.png"
    saved_path = make_qr(url, outpath)
    return suc, raw_phone, phone_norm, url, saved_path


def main():
    p = argparse.ArgumentParser(
        description="Genera QR de WhatsApp desde un JSON sucursal->telefono."
    )
    p.add_argument("--json", default="phones.json", help="Ruta al JSON (por defecto: phones.json)")
    p.add_argument("--text", required=True, help="Texto a prellenar en WhatsApp")
    p.add_argument("--outdir", default="qrs", help="Carpeta de salida (por defecto: qrs)")
    p.add_argument("--country", default="54", help="Codigo de pais sin + (defecto: 54)")
    p.add_argument(
        "--ar-mobile",
        action="store_true",
        help="Para Argentina: aplica formato movil 549 (quita 0/15).",
    )
    p.add_argument("--suc", help="Generar 1 solo QR (ej: 035). Si no se pasa, genera todos.")
    args = p.parse_args()

    phones = load_phones(Path(args.json))
    outdir = Path(args.outdir)

    rows = []
    if args.suc:
        if args.suc not in phones:
            raise SystemExit(f"Sucursal {args.suc} no encontrada en {args.json}")
        rows.append(process_one(args.suc, phones[args.suc], args.text, outdir, args.country, args.ar_mobile))
    else:
        for suc, tel in phones.items():
            rows.append(process_one(suc, tel, args.text, outdir, args.country, args.ar_mobile))

    print("Listo. QR generados:")
    for suc, raw, norm, url, saved_path in rows:
        print(f"- Suc. {suc}: {raw} -> {norm}")
        print(f"  URL: {url}")
        print(f"  Archivo: {saved_path}")


if __name__ == "__main__":
    main()
