#!/usr/bin/env python3
import json
import argparse
from urllib.parse import quote_plus

try:
    import qrcode
except Exception as exc:
    raise SystemExit(
        "No se pudo importar qrcode/Pillow. Instala con:\n"
        "  pip install --upgrade pillow qrcode[pil]\n"
        f"Detalle: {exc}"
    )

# Cargar JSON con telefonos
with open("phones.json", "r", encoding="utf-8") as f:
    PHONES = json.load(f)


def digits_only(text: str) -> str:
    """Quita todo lo que no sea numero."""
    import re
    return re.sub(r"\D+", "", text)


def build_wa_link(phone: str, text: str, country: str = "54") -> str:
    """Construye el link de WhatsApp (+<country><phone>)."""
    phone_norm = f"{country}{phone}"
    return f"https://wa.me/{phone_norm}?text={quote_plus(text)}"


def make_qr(data: str, outfile: str) -> None:
    img = qrcode.make(data)
    img.save(outfile)


def main():
    parser = argparse.ArgumentParser(description="Genera un QR de WhatsApp segun sucursal.")
    parser.add_argument("--suc", required=True, help="Codigo de sucursal (ej: 035)")
    parser.add_argument("--text", required=True, help="Texto a enviar")
    parser.add_argument("--out", default="whatsapp_qr.png", help="Archivo de salida (PNG)")
    parser.add_argument("--country", default="54", help="Codigo de pais sin + (por defecto 54)")
    args = parser.parse_args()

    if args.suc not in PHONES:
        raise SystemExit(f"Sucursal {args.suc} no encontrada en phones.json")

    raw_phone = PHONES[args.suc]
    phone_clean = digits_only(str(raw_phone))
    if not phone_clean:
        raise SystemExit(f"Telefono vacio para sucursal {args.suc}")

    url = build_wa_link(phone_clean, args.text, args.country)
    make_qr(url, args.out)

    print("Listo, QR generado.")
    print(f"Sucursal: {args.suc}")
    print(f"Telefono: {raw_phone} -> {phone_clean}")
    print(f"Link: {url}")
    print(f"Guardado en: {args.out}")


if __name__ == "__main__":
    main()
