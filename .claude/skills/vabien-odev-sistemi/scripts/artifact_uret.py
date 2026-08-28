#!/usr/bin/env python3
"""
VaBien Ödev Sistemi — öğrenci testini Artifact olarak yayına hazırlar.

Üretilen tek dosyalık testi (01-ogrenci-testi.html) Artifact sarmalayıcısının
beklediği biçime çevirir: <!doctype>, <html>, <head>, <body> etiketleri
atılır; <title>, Google Fonts <link>, <style> ve gövde içeriği sırayla
yazılır. Sarmalayıcı bunları kendi iskeletine yerleştirir.

Neden gerekli: öğrenciye .html dosyası göndermek telefonda çoğu zaman
indirme olarak gelir ve açılmaz. Artifact olarak yayınlandığında öğrenci
bir bağlantıya dokunup testi doğrudan tarayıcıda çözer.

Kullanım:
    python3 artifact_uret.py --input 01-ogrenci-testi.html --output test.artifact.html
"""

import argparse
import re
import sys
from pathlib import Path

BASLIK = re.compile(r"<title>(.*?)</title>", re.DOTALL | re.IGNORECASE)
FONT_LINK = re.compile(r'<link[^>]*fonts\.googleapis\.com[^>]*>', re.IGNORECASE)
STIL = re.compile(r"<style>.*?</style>", re.DOTALL | re.IGNORECASE)
GOVDE = re.compile(r"<body[^>]*>(.*?)</body>", re.DOTALL | re.IGNORECASE)

YASAK = re.compile(r"<!doctype|<html[\s>]|<head[\s>]|<body[\s>]", re.IGNORECASE)


def cevir(kaynak: str, yeni_baslik: str | None = None) -> tuple[str, str]:
    baslik = BASLIK.search(kaynak)
    stil = STIL.search(kaynak)
    govde = GOVDE.search(kaynak)

    eksik = [ad for ad, e in (("<title>", baslik), ("<style>", stil), ("<body>", govde)) if not e]
    if eksik:
        raise ValueError(f"kaynakta bulunamadı: {', '.join(eksik)}")

    ad = yeni_baslik or baslik.group(1).strip()
    parcalar = [f"<title>{ad}</title>"]
    parcalar += FONT_LINK.findall(kaynak)          # CSP yalnızca Google Fonts'a izin verir
    parcalar.append(stil.group(0))
    parcalar.append(govde.group(1).strip())

    cikti = "\n".join(parcalar)

    kalan = YASAK.search(cikti)
    if kalan:
        raise ValueError(f"çıktıda yasak iskelet etiketi kaldı: {kalan.group(0)!r}")

    return ad, cikti


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="üretilmiş öğrenci testi HTML'i")
    ap.add_argument("--output", required=True, help="yazılacak Artifact HTML'i")
    ap.add_argument("--title", help="Artifact adı — kısa, konuya özgü isim "
                                    "(ör. 'Passato Prossimo Testi'). Verilmezse "
                                    "kaynaktaki <title> kullanılır.")
    args = ap.parse_args()

    try:
        kaynak = Path(args.input).read_text(encoding="utf-8")
        baslik, cikti = cevir(kaynak, args.title)
    except (OSError, ValueError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1

    yol = Path(args.output)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(cikti, encoding="utf-8")
    print(f"✓ {yol}  · başlık: {baslik}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
