#!/usr/bin/env python3
"""
VaBien Ödev Sistemi — sonuç kodu üretici / çözücü.

Öğrenci testi bitirdiğinde tarayıcı kısa bir kod üretir. Öğrenci kodu
öğretmene gönderir (WhatsApp, e-posta). Öğretmen kodu çözdürüp hangi
soruların yanlış yapıldığını görür. Sunucu, hesap veya internet gerekmez.

Kod formatı (v1):

    VB1-ESA2-PIND-24/40-38-K7M3P0Q2-C9
    │   │    │    │     │  │        └─ checksum (2 hane)
    │   │    │    │     │  └────────── yanlışların bitmask'i (Crockford base32)
    │   │    │    │     └───────────── harcanan süre (dakika)
    │   │    │    └─────────────────── skor / toplam soru
    │   │    └──────────────────────── konu kodu (4 hane)
    │   └───────────────────────────── dil (ES/IT) + seviye (A1/A2/B1/B2)
    └───────────────────────────────── format sürümü

Kullanım:

    # kod üret
    python3 sonuc_kodu.py encode --lang es --level a2 --topic PIND \
        --total 40 --wrong 3,7,12,19 --minutes 38

    # kod çöz
    python3 sonuc_kodu.py decode "VB1-ESA2-PIND-36/40-38-K7M3P0Q2-C9"

    # cevap dağılımını denetle
    python3 sonuc_kodu.py check-dagilim sorular.json
"""

import argparse
import json
import math
import re
import sys

# Crockford base32 — I, L, O, U yok (1/I, 0/O karışmasın diye).
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
BASE = len(ALPHABET)

DILLER = {"es", "it"}
SEVIYELER = {"A1", "A2", "B1", "B2"}
FORMAT = "VB1"

KOD_DESENI = re.compile(
    r"^VB1-(ES|IT)(A1|A2|B1|B2)-([0-9A-Z]{4})-(\d+)/(\d+)-(\d+)-([0-9A-Z]+)-([0-9A-Z]{2})$"
)


# ---------------------------------------------------------------- base32

def b32_encode(sayi: int, uzunluk: int) -> str:
    """Tam sayıyı sabit uzunlukta Crockford base32 metne çevirir."""
    if sayi < 0:
        raise ValueError("negatif sayı kodlanamaz")
    haneler = []
    for _ in range(uzunluk):
        haneler.append(ALPHABET[sayi % BASE])
        sayi //= BASE
    if sayi:
        raise ValueError("sayı verilen uzunluğa sığmıyor")
    return "".join(reversed(haneler))


def b32_decode(metin: str) -> int:
    """Crockford base32 metni tam sayıya çevirir."""
    sayi = 0
    for karakter in metin:
        indeks = ALPHABET.find(karakter)
        if indeks < 0:
            raise ValueError(f"geçersiz karakter: {karakter!r}")
        sayi = sayi * BASE + indeks
    return sayi


def bitmask_uzunlugu(toplam: int) -> int:
    """Verilen soru sayısı için kaç base32 hanesi gerektiğini döndürür."""
    return max(1, math.ceil(toplam / 5))


# -------------------------------------------------------------- checksum

def checksum(govde: str) -> str:
    """Elle kopyalanırken bozulan kodları yakalamak için 2 haneli kontrol."""
    toplam = 0
    for sira, karakter in enumerate(govde):
        toplam += ord(karakter) * (sira + 1)
    return b32_encode(toplam % (BASE * BASE), 2)


# ---------------------------------------------------------------- encode

def kod_uret(lang: str, level: str, topic: str, total: int,
             wrong: list[int], minutes: int) -> str:
    lang = lang.lower()
    level = level.upper()
    topic = topic.upper()

    if lang not in DILLER:
        raise ValueError(f"dil ES veya IT olmalı, gelen: {lang}")
    if level not in SEVIYELER:
        raise ValueError(f"seviye A1/A2/B1/B2 olmalı, gelen: {level}")
    if not re.fullmatch(r"[0-9A-Z]{4}", topic):
        raise ValueError(f"konu kodu 4 haneli büyük harf/rakam olmalı, gelen: {topic}")
    if total < 1:
        raise ValueError("toplam soru sayısı en az 1 olmalı")

    yanlislar = sorted(set(wrong))
    for numara in yanlislar:
        if not 1 <= numara <= total:
            raise ValueError(f"yanlış soru numarası aralık dışı: {numara}")

    bitmask = 0
    for numara in yanlislar:
        bitmask |= 1 << (numara - 1)

    skor = total - len(yanlislar)
    govde = "-".join([
        FORMAT,
        f"{lang.upper()}{level}",
        topic,
        f"{skor}/{total}",
        str(minutes),
        b32_encode(bitmask, bitmask_uzunlugu(total)),
    ])
    return f"{govde}-{checksum(govde)}"


# ---------------------------------------------------------------- decode

def kod_coz(kod: str) -> dict:
    kod = kod.strip().upper().replace(" ", "")
    eslesme = KOD_DESENI.match(kod)
    if not eslesme:
        raise ValueError(
            "kod formatı tanınmadı. Beklenen: VB1-ESA2-PIND-24/40-38-K7M3P0Q2-C9"
        )

    dil, seviye, konu, skor_s, toplam_s, dakika_s, maske_s, gelen_chk = eslesme.groups()
    skor, toplam, dakika = int(skor_s), int(toplam_s), int(dakika_s)

    govde = kod.rsplit("-", 1)[0]
    if checksum(govde) != gelen_chk:
        raise ValueError(
            "checksum tutmuyor — kod eksik ya da yanlış kopyalanmış. "
            "Öğrenciden kodu tekrar göndermesini iste."
        )

    if len(maske_s) != bitmask_uzunlugu(toplam):
        raise ValueError("bitmask uzunluğu soru sayısıyla uyuşmuyor")

    bitmask = b32_decode(maske_s)
    yanlislar = [n for n in range(1, toplam + 1) if bitmask >> (n - 1) & 1]

    if bitmask >> toplam:
        raise ValueError("bitmask toplam soru sayısının ötesinde bit içeriyor")
    if skor != toplam - len(yanlislar):
        raise ValueError(
            f"skor tutarsız: kodda {skor}/{toplam} yazıyor ama "
            f"{len(yanlislar)} yanlış işaretlenmiş"
        )

    return {
        "dil": dil,
        "seviye": seviye,
        "konu_kodu": konu,
        "skor": skor,
        "toplam": toplam,
        "yuzde": round(skor / toplam * 100),
        "sure_dakika": dakika,
        "yanlis_sorular": yanlislar,
        "dogru_sayisi": skor,
        "yanlis_sayisi": len(yanlislar),
    }


# --------------------------------------------------------- cevap dağılımı

def dagilim_denetle(yol: str) -> int:
    """Soru JSON'unda A/B/C/D doğru cevap dağılımının dengeli olduğunu doğrular."""
    with open(yol, encoding="utf-8") as dosya:
        veri = json.load(dosya)

    sorular = veri["questions"] if isinstance(veri, dict) else veri
    harfler = ["A", "B", "C", "D"]
    sayac = {harf: 0 for harf in harfler}

    for soru in sorular:
        if "correct" in soru:
            harf = str(soru["correct"]).upper()
        elif "answer" in soru:
            harf = harfler[int(soru["answer"])]
        else:
            raise ValueError(f"soru {soru.get('id', '?')}: 'correct' ya da 'answer' yok")
        if harf not in sayac:
            raise ValueError(f"soru {soru.get('id', '?')}: geçersiz cevap {harf!r}")
        sayac[harf] += 1

    toplam = len(sorular)
    alt_sinir = max(0, toplam // 4 - 2)

    print(f"Toplam soru: {toplam} · alt sınır: her harften en az {alt_sinir}")
    sorunlu = False
    for harf in harfler:
        adet = sayac[harf]
        durum = "OK " if adet >= alt_sinir else "DÜŞÜK"
        if adet < alt_sinir:
            sorunlu = True
        print(f"  {harf}: {adet:>3}  {durum}")

    etiketsiz = [s.get("id", "?") for s in sorular if not s.get("skill")]
    if etiketsiz:
        sorunlu = True
        print(f"UYARI: 'skill' etiketi olmayan sorular: {etiketsiz}")

    if sorunlu:
        print("\nDağılım dengesiz ya da etiket eksik — sorular düzeltilmeli.")
        return 1
    print("\nDağılım dengeli, tüm sorular etiketli.")
    return 0


# ------------------------------------------------------------------- CLI

def main() -> int:
    ayrıştırıcı = argparse.ArgumentParser(description=__doc__,
                                          formatter_class=argparse.RawDescriptionHelpFormatter)
    altlar = ayrıştırıcı.add_subparsers(dest="komut", required=True)

    enc = altlar.add_parser("encode", help="sonuç kodu üret")
    enc.add_argument("--lang", required=True, help="es veya it")
    enc.add_argument("--level", required=True, help="A1/A2/B1/B2")
    enc.add_argument("--topic", required=True, help="4 haneli konu kodu, ör. PIND")
    enc.add_argument("--total", type=int, required=True, help="toplam soru sayısı")
    enc.add_argument("--wrong", default="", help="yanlış soru numaraları, virgülle")
    enc.add_argument("--minutes", type=int, default=0, help="harcanan süre (dk)")

    dec = altlar.add_parser("decode", help="sonuç kodunu çöz")
    dec.add_argument("kod")

    chk = altlar.add_parser("check-dagilim", help="cevap dağılımını denetle")
    chk.add_argument("json_yolu")

    args = ayrıştırıcı.parse_args()

    try:
        if args.komut == "encode":
            yanlislar = [int(p) for p in args.wrong.split(",") if p.strip()]
            print(kod_uret(args.lang, args.level, args.topic,
                           args.total, yanlislar, args.minutes))
            return 0

        if args.komut == "decode":
            print(json.dumps(kod_coz(args.kod), ensure_ascii=False, indent=2))
            return 0

        return dagilim_denetle(args.json_yolu)

    except (ValueError, KeyError, OSError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
