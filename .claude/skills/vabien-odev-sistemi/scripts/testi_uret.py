#!/usr/bin/env python3
"""
VaBien Ödev Sistemi — öğrenci testi HTML üretici.

Ödev JSON'unu alır, assets/ogrenci-testi-template.html şablonunu doldurur ve
tek dosyalık öğrenci testini yazar.

Kullanım:
    python3 testi_uret.py --input odev.json --output 01-ogrenci-testi.html

JSON şeması:
{
  "konu_baslik": "Pretérito Indefinido",
  "konu_kodu": "PIND",          // 4 hane, sonuç kodunda kullanılır
  "seviye": "A2",
  "dil": "es",                  // es | it
  "sure_dakika": 45,
  "skills": {
    "duzenli":  {"ad": "Düzenli fiiller",  "renk": "#2e8b57"},
    "duzensiz": {"ad": "Düzensiz fiiller", "renk": "#c0392b"}
  },
  "questions": [
    {"id": 1, "skill": "duzenli", "hint": "Doğru çekimi seç:",
     "ctx": "Ayer por la tarde", "text": "Yo ___ al cine.",
     "options": ["fui","iba","voy","iré"], "answer": 0,
     "exp": "<strong>Fui</strong> — ir fiilinin indefinido 1. tekil formu."}
  ]
}
"""

import argparse
import json
import sys
from pathlib import Path

SABLON = Path(__file__).resolve().parent.parent / "assets" / "ogrenci-testi-template.html"

ZORUNLU_SORU_ALANLARI = ("skill", "text", "options", "answer")


def dogrula(odev: dict) -> list[str]:
    """Üretimi durduracak hataları toplar."""
    hatalar = []

    for alan in ("konu_baslik", "konu_kodu", "seviye", "dil", "sure_dakika", "questions"):
        if alan not in odev:
            hatalar.append(f"üst düzey alan eksik: {alan}")
    if hatalar:
        return hatalar

    if odev["dil"].lower() not in ("es", "it"):
        hatalar.append(f"dil 'es' ya da 'it' olmalı, gelen: {odev['dil']}")
    if odev["seviye"].upper() not in ("A1", "A2", "B1", "B2"):
        hatalar.append(f"seviye A1/A2/B1/B2 olmalı, gelen: {odev['seviye']}")
    if len(odev["konu_kodu"]) != 4 or not odev["konu_kodu"].isalnum():
        hatalar.append(f"konu_kodu 4 haneli alfanümerik olmalı, gelen: {odev['konu_kodu']}")

    sorular = odev["questions"]
    if not sorular:
        hatalar.append("soru listesi boş")
        return hatalar

    skills = odev.get("skills", {})
    for sira, soru in enumerate(sorular, start=1):
        etiket = f"soru {soru.get('id', sira)}"
        for alan in ZORUNLU_SORU_ALANLARI:
            if alan not in soru:
                hatalar.append(f"{etiket}: '{alan}' alanı eksik")
        if "options" in soru and len(soru["options"]) != 4:
            hatalar.append(f"{etiket}: 4 şık olmalı, {len(soru['options'])} var")
        if "answer" in soru and not 0 <= soru["answer"] <= 3:
            hatalar.append(f"{etiket}: answer 0-3 arasında olmalı, {soru['answer']} var")
        if soru.get("skill") and skills and soru["skill"] not in skills:
            hatalar.append(f"{etiket}: '{soru['skill']}' etiketi skills sözlüğünde tanımlı değil")
        if not soru.get("exp"):
            hatalar.append(f"{etiket}: açıklama (exp) yok — yanlış yapan öğrenci nedenini göremez")

    # cevap dağılımı
    harfler = ["A", "B", "C", "D"]
    sayac = {h: 0 for h in harfler}
    for soru in sorular:
        if "answer" in soru and 0 <= soru["answer"] <= 3:
            sayac[harfler[soru["answer"]]] += 1
    alt_sinir = max(0, len(sorular) // 4 - 2)
    dusuk = [h for h in harfler if sayac[h] < alt_sinir]
    if dusuk:
        hatalar.append(
            f"cevap dağılımı dengesiz — {', '.join(dusuk)} şıkkı az kullanılmış "
            f"(dağılım: {sayac}, her harften en az {alt_sinir} olmalı)"
        )

    return hatalar


def uret(odev: dict) -> str:
    sablon = SABLON.read_text(encoding="utf-8")

    sorular_js = json.dumps(odev["questions"], ensure_ascii=False, indent=2)
    skills_js = json.dumps(odev.get("skills", {}), ensure_ascii=False, indent=2)

    yerine = {
        "{{KONU_BASLIK}}": odev["konu_baslik"],
        "{{SEVIYE}}": odev["seviye"].upper(),
        "{{DIL}}": odev["dil"].lower(),
        "{{KONU_KODU}}": odev["konu_kodu"].upper(),
        "{{SURE_DAKIKA}}": str(odev["sure_dakika"]),
        "{{SKILL_ETIKETLERI}}": skills_js,
        "{{SORULAR}}": sorular_js,
    }
    for anahtar, deger in yerine.items():
        sablon = sablon.replace(anahtar, deger)

    kalan = [p for p in yerine if p in sablon]
    if kalan:
        raise ValueError(f"şablonda doldurulmamış yer tutucu kaldı: {kalan}")

    return sablon


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="ödev JSON yolu")
    ap.add_argument("--output", required=True, help="yazılacak HTML yolu")
    ap.add_argument("--zorla", action="store_true",
                    help="doğrulama hatalarına rağmen üret (tavsiye edilmez)")
    args = ap.parse_args()

    try:
        odev = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as hata:
        print(f"HATA: JSON okunamadı — {hata}", file=sys.stderr)
        return 1

    hatalar = dogrula(odev)
    if hatalar:
        print("Doğrulama hataları:", file=sys.stderr)
        for h in hatalar:
            print(f"  • {h}", file=sys.stderr)
        if not args.zorla:
            print("\nÜretim durduruldu. Düzeltip tekrar çalıştır "
                  "(ya da --zorla ile geç).", file=sys.stderr)
            return 1
        print("\n--zorla verildi, hatalara rağmen üretiliyor.\n", file=sys.stderr)

    try:
        html = uret(odev)
    except (KeyError, ValueError, OSError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1

    cikti = Path(args.output)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(html, encoding="utf-8")
    print(f"✓ {cikti}  ({len(odev['questions'])} soru, {odev['sure_dakika']} dk)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
