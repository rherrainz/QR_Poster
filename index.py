#!/usr/bin/env python3
import json
import argparse
from urllib.parse import quote_plus
import qrcode

# Cargar JSON con teléfonos
with open("phones.json", "r", encoding="utf-8") as f:
    PHONES = json.load(f)

def build_wa_link(phone: str, text: str, country="54") -> str:
    """
    Construye el link de WhatsApp. 
    Por defecto uso +54 (Argentina).
    """
    phone_norm = f"{country}{phone}"
    return f"https://wa.me/{phone_norm}?text={quote_plus(text)}"

def make_qr(data: str, outfile: str) -> None:
    img = qrcode.make(data)
    img.save(outfile)

def main():
    parser = argparse.ArgumentParser(description="Genera QR de WhatsApp según sucursal.")
    parser.add_argument("--suc", required=True, help="Código de sucursal (ej: 035)")
    parser.add_argument("--text", required=True, help="Texto a enviar")
    parser.add_argument("--out", default="whatsapp_qr.png", help="Archivo de salida")
    parser.add_argument("--country", default="54", help="Código de país, por defecto 54 (Argentina)")
    args = parser.parse_args()

    if args.suc not in PHONES:
        raise SystemExit(f"Sucursal {args.suc} no encontrada en phones.json")

    phone = PHONES[args.suc]
    url = build_wa_link(phone, args.text, args.country)
    make_qr(url, args.out)

    print("✅ QR generado")
    print(f"Sucursal: {args.suc}")
    print(f"Teléfono: {phone}")
    print(f"Link: {url}")
    print(f"Guardado en: {args.out}")

if __name__ == "__main__":
    main()
