#!/usr/bin/env python3
"""
VaBien Ödev Sistemi — PDF üretici.

İki çıktı üretir:

  --mode anahtar   Öğretmen cevap anahtarı: hızlı anahtar tablosu, detaylı
                   cevaplar + açıklamalar, beceri haritası, sonuç kodu
                   çözme talimatı. Öğrenciye verilmez.

  --mode kagit     Öğrenci çalışma kağıdı: kural özeti, çekim tabloları,
                   elle doldurulacak alıştırmalar. Cevap içermez.

Kullanım:
    python3 odev_pdf.py --input odev.json --mode anahtar --output 02-ogretmen-anahtari.pdf
    python3 odev_pdf.py --input odev.json --mode kagit   --output 03-calisma-kagidi.pdf

Türkçe/İspanyolca/İtalyanca karakterler için DejaVu Sans zorunludur;
ReportLab'in varsayılan Helvetica'sı ş, ğ, ı, İ karakterlerini basmaz.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

# --- marka renkleri (design-system.md) -------------------------------------
KREM = colors.HexColor("#faf6ec")
NAVY = colors.HexColor("#1a1a2e")
ALTIN = colors.HexColor("#d4af37")
GRI = colors.HexColor("#7a7a7a")
YESIL = colors.HexColor("#2e8b57")
KIRMIZI = colors.HexColor("#c0392b")

FONT_DIZIN = Path("/usr/share/fonts/truetype/dejavu")
KENAR = 2 * cm


def fontlari_yukle() -> None:
    """
    DejaVu Sans ailesini kaydeder.

    Düz ve kalın yüzler zorunludur — bunlarsız Türkçe karakterler basılmaz.
    Eğik (Oblique) yüz bazı kurulumlarda bulunmaz; o durumda düz yüz aynı
    isimle kaydedilir. Metin eğik görünmez ama karakterler doğru çıkar;
    üretimi durdurmak için yeterli bir sebep değildir.
    """
    zorunlu = {
        "DejaVuSans": "DejaVuSans.ttf",
        "DejaVuSans-Bold": "DejaVuSans-Bold.ttf",
    }
    for ad, dosya in zorunlu.items():
        yol = FONT_DIZIN / dosya
        if not yol.exists():
            raise FileNotFoundError(
                f"DejaVu fontu bulunamadı: {yol}\n"
                "Kur: apt-get install -y fonts-dejavu\n"
                "Helvetica ile üretilmez — Türkçe karakterler bozulur."
            )
        pdfmetrics.registerFont(TTFont(ad, str(yol)))

    egik = FONT_DIZIN / "DejaVuSans-Oblique.ttf"
    kaynak = egik if egik.exists() else FONT_DIZIN / "DejaVuSans.ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans-Oblique", str(kaynak)))
    if not egik.exists():
        print("Not: DejaVuSans-Oblique.ttf yok, eğik metinler düz basılacak.",
              file=sys.stderr)

    # Aile kaydı olmadan Paragraph içindeki <b> ve <i> etiketleri SESSİZCE
    # yok sayılır — açıklamalardaki vurgular kaybolur. Bu satır şart.
    pdfmetrics.registerFontFamily(
        "DejaVuSans",
        normal="DejaVuSans",
        bold="DejaVuSans-Bold",
        italic="DejaVuSans-Oblique",
        boldItalic="DejaVuSans-Bold",
    )


def stiller() -> dict:
    ortak = {"fontName": "DejaVuSans", "textColor": NAVY}
    return {
        "kapak_marka": ParagraphStyle("kapak_marka", fontName="DejaVuSans-Bold", fontSize=26,
                                      leading=32, alignment=TA_CENTER, textColor=ALTIN),
        "kapak_baslik": ParagraphStyle("kapak_baslik", fontName="DejaVuSans-Bold", fontSize=23,
                                       leading=29, alignment=TA_CENTER, textColor=NAVY),
        "kapak_alt": ParagraphStyle("kapak_alt", fontName="DejaVuSans-Oblique", fontSize=12,
                                    leading=17, alignment=TA_CENTER, textColor=GRI),
        "h1": ParagraphStyle("h1", fontName="DejaVuSans-Bold", textColor=NAVY, fontSize=17, leading=22, spaceBefore=14, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="DejaVuSans-Bold", textColor=NAVY, fontSize=13, leading=18, spaceBefore=10, spaceAfter=5),
        "govde": ParagraphStyle("govde", **ortak, fontSize=11, leading=16.5, spaceAfter=6,
                                alignment=TA_LEFT),
        "kucuk": ParagraphStyle("kucuk", fontName="DejaVuSans", fontSize=9.5, leading=14,
                                textColor=GRI, spaceAfter=4),
        "soru": ParagraphStyle("soru", **ortak, fontSize=11, leading=16, spaceBefore=7,
                               spaceAfter=2),
        "sik": ParagraphStyle("sik", fontName="DejaVuSans", fontSize=10, leading=14.5,
                              leftIndent=14, textColor=NAVY),
        "sik_dogru": ParagraphStyle("sik_dogru", fontName="DejaVuSans-Bold", fontSize=10,
                                    leading=14.5, leftIndent=14, textColor=YESIL),
        "aciklama": ParagraphStyle("aciklama", fontName="DejaVuSans-Oblique", fontSize=9.5,
                                   leading=14, leftIndent=14, textColor=GRI, spaceAfter=3),
        "kural": ParagraphStyle("kural", **ortak, fontSize=10.5, leading=15.5,
                                leftIndent=10, rightIndent=10, spaceBefore=4, spaceAfter=4),
        "bosluk_madde": ParagraphStyle("bosluk_madde", **ortak, fontSize=11, leading=24),
    }


def sayfa_cizimi(canvas, doc):
    """Her sayfanın krem zemini, altın çizgisi ve alt bilgisi."""
    canvas.saveState()
    canvas.setFillColor(KREM)
    canvas.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)

    canvas.setStrokeColor(ALTIN)
    canvas.setLineWidth(1.5)
    canvas.line(KENAR, A4[1] - KENAR + 0.5 * cm, A4[0] - KENAR, A4[1] - KENAR + 0.5 * cm)

    canvas.setFont("DejaVuSans", 8)
    canvas.setFillColor(GRI)
    canvas.drawString(KENAR, KENAR - 0.9 * cm, doc.altbilgi)
    canvas.drawRightString(A4[0] - KENAR, KENAR - 0.9 * cm, f"Sayfa {doc.page}")
    canvas.restoreState()


def belge(cikti: Path, altbilgi: str) -> BaseDocTemplate:
    doc = BaseDocTemplate(str(cikti), pagesize=A4,
                          leftMargin=KENAR, rightMargin=KENAR,
                          topMargin=KENAR, bottomMargin=KENAR)
    doc.altbilgi = altbilgi
    cerceve = Frame(KENAR, KENAR, A4[0] - 2 * KENAR, A4[1] - 2 * KENAR, id="ana")
    doc.addPageTemplates([PageTemplate(id="sayfa", frames=[cerceve], onPage=sayfa_cizimi)])
    return doc


ENTITY = re.compile(r"&(?:[a-zA-Z][a-zA-Z0-9]{1,10}|#\d{1,5}|#x[0-9a-fA-F]{1,4});")


def kacis(metin: str) -> str:
    """
    Çıplak & işaretini kaçırır; hazır entity'lere ve <em>/<strong> gibi
    biçim etiketlerine dokunmaz — ReportLab bunları yorumlayacak.
    """
    return ENTITY.sub(lambda e: e.group(0).replace("&", "\x00"),
                      metin).replace("&", "&amp;").replace("\x00", "&")


def kapak(odev: dict, st: dict, alt_yazi: str) -> list:
    return [
        Spacer(1, 3.5 * cm),
        Paragraph("VaBien Akademi", st["kapak_marka"]),
        Spacer(1, 0.5 * cm),
        Paragraph(kacis(odev["konu_baslik"]), st["kapak_baslik"]),
        Spacer(1, 0.7 * cm),
        Table([[odev["seviye"].upper()]], colWidths=[2.2 * cm], rowHeights=[0.95 * cm],
              style=TableStyle([
                  ("BACKGROUND", (0, 0), (-1, -1), ALTIN),
                  ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                  ("FONTNAME", (0, 0), (-1, -1), "DejaVuSans-Bold"),
                  ("FONTSIZE", (0, 0), (-1, -1), 14),
                  ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                  ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ]), hAlign="CENTER"),
        Spacer(1, 0.8 * cm),
        Paragraph(alt_yazi, st["kapak_alt"]),
        Spacer(1, 0.4 * cm),
        Paragraph(f"{len(odev['questions'])} soru · {odev['sure_dakika']} dakika · "
                  f"konu kodu <b>{odev['konu_kodu'].upper()}</b>", st["kapak_alt"]),
        PageBreak(),
    ]


def tablo_ciz(baslik_satiri: list, satirlar: list, genislikler: list) -> Table:
    t = Table([baslik_satiri] + satirlar, colWidths=genislikler, repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "DejaVuSans"),
        ("FONTNAME", (0, 0), (-1, 0), "DejaVuSans-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), ALTIN),
        ("TEXTCOLOR", (0, 1), (-1, -1), NAVY),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, ALTIN),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


# =========================================================== CEVAP ANAHTARI

def anahtar_akisi(odev: dict, st: dict) -> list:
    harfler = ["A", "B", "C", "D"]
    sorular = odev["questions"]
    skills = odev.get("skills", {})
    akis = kapak(odev, st, "Öğretmen Cevap Anahtarı")

    # --- hızlı anahtar: 4 sütunlu ızgara ---
    akis.append(Paragraph("Hızlı Anahtar", st["h1"]))
    akis.append(Paragraph("Kağıt üzerinden hızlı okuma için. Detaylı açıklamalar sonraki bölümde.",
                          st["kucuk"]))
    akis.append(Spacer(1, 0.3 * cm))

    sutun = 4
    satir_sayisi = -(-len(sorular) // sutun)
    basliklar, satirlar = [], []
    for _ in range(sutun):
        basliklar += ["No", "Cvp"]
    for r in range(satir_sayisi):
        satir = []
        for c in range(sutun):
            i = c * satir_sayisi + r
            if i < len(sorular):
                satir += [str(sorular[i]["id"]), harfler[sorular[i]["answer"]]]
            else:
                satir += ["", ""]
        satirlar.append(satir)
    akis.append(tablo_ciz(basliklar, satirlar, [1.15 * cm, 1.15 * cm] * sutun))

    # --- beceri haritası ---
    akis.append(Paragraph("Beceri Haritası", st["h1"]))
    akis.append(Paragraph(
        "Öğrenci sonuç kodu gönderdiğinde, koddan çıkan yanlış soru numaralarını "
        "bu tablodan becerilere çevir. Hangi alt konunun çalışılması gerektiği buradan okunur.",
        st["kucuk"]))
    akis.append(Spacer(1, 0.3 * cm))

    harita = {}
    for s in sorular:
        harita.setdefault(s.get("skill", "genel"), []).append(str(s["id"]))
    harita_satirlari = [
        [skills.get(k, {}).get("ad", k), str(len(v)), ", ".join(v)]
        for k, v in harita.items()
    ]
    t = tablo_ciz(["Beceri", "Soru", "Soru numaraları"], harita_satirlari,
                  [5 * cm, 1.4 * cm, 10.6 * cm])
    t.setStyle(TableStyle([("ALIGN", (0, 1), (0, -1), "LEFT"),
                           ("ALIGN", (2, 1), (2, -1), "LEFT"),
                           ("FONTSIZE", (2, 1), (2, -1), 8.5)]))
    akis.append(t)

    # --- sonuç kodu talimatı ---
    akis.append(Paragraph("Sonuç Kodunu Çözme", st["h1"]))
    akis.append(Paragraph(
        "Öğrenci testi bitirince <b>VB1-</b> ile başlayan bir kod alır ve sana gönderir. "
        "Kodu çözmek için:", st["govde"]))
    akis.append(Table(
        [[Paragraph('python3 sonuc_kodu.py decode "VB1-'
                    f'{odev["dil"].upper()}{odev["seviye"].upper()}-'
                    f'{odev["konu_kodu"].upper()}-30/{len(sorular)}-42-XXXXXXXX-YY"',
                    ParagraphStyle("kod", fontName="DejaVuSans", fontSize=8.5,
                                   leading=13, textColor=NAVY))]],
        colWidths=[17 * cm],
        style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#efe9d8")),
                          ("BOX", (0, 0), (-1, -1), 0.5, ALTIN),
                          ("LEFTPADDING", (0, 0), (-1, -1), 10),
                          ("TOPPADDING", (0, 0), (-1, -1), 8),
                          ("BOTTOMPADDING", (0, 0), (-1, -1), 8)])))
    akis.append(Spacer(1, 0.25 * cm))
    akis.append(Paragraph(
        "Çıktıdaki <b>yanlis_sorular</b> listesini yukarıdaki beceri haritasıyla eşleştir. "
        "Kod reddedilirse eksik kopyalanmıştır — öğrenciden tekrar iste, tahmin etme.",
        st["kucuk"]))

    akis.append(PageBreak())

    # --- detaylı anahtar ---
    akis.append(Paragraph("Detaylı Cevap Anahtarı", st["h1"]))
    for s in sorular:
        blok = [Paragraph(
            f"<b>{s['id']}.</b> {kacis(s['text'])}"
            f"  <font size=8 color='#7a7a7a'>[{skills.get(s.get('skill'), {}).get('ad', s.get('skill', '—'))}]</font>",
            st["soru"])]
        if s.get("ctx"):
            blok.append(Paragraph(f"<i>{kacis(s['ctx'])}</i>", st["kucuk"]))
        for i, secenek in enumerate(s["options"]):
            dogru = i == s["answer"]
            isaret = "✓" if dogru else "○"
            blok.append(Paragraph(f"{isaret} <b>{harfler[i]})</b> {kacis(secenek)}",
                                  st["sik_dogru"] if dogru else st["sik"]))
        if s.get("exp"):
            blok.append(Paragraph(kacis(s["exp"]), st["aciklama"]))
        akis.append(KeepTogether(blok))

    # --- çalışma kağıdı cevapları ---
    kagit = odev.get("kagit", {})
    if kagit.get("alistirmalar"):
        akis.append(PageBreak())
        akis.append(Paragraph("Çalışma Kağıdı Cevapları", st["h1"]))
        akis.append(Paragraph("03-calisma-kagidi.pdf dosyasındaki alıştırmaların karşılıkları.",
                              st["kucuk"]))
        for alistirma in kagit["alistirmalar"]:
            akis.append(Paragraph(kacis(alistirma["baslik"]), st["h2"]))
            if alistirma["tip"] == "eslestirme":
                for cift in alistirma["ciftler"]:
                    akis.append(Paragraph(f"{kacis(cift['sol'])} → <b>{kacis(cift['sag'])}</b>",
                                          st["sik"]))
            elif alistirma["tip"] == "dogru-yanlis":
                for n, m in enumerate(alistirma["maddeler"], 1):
                    karsilik = "DOĞRU" if m["a"] else "YANLIŞ"
                    akis.append(Paragraph(f"{n}. {kacis(m['q'])} → <b>{karsilik}</b>", st["sik"]))
            else:
                for n, m in enumerate(alistirma["maddeler"], 1):
                    akis.append(Paragraph(f"{n}. {kacis(m['q'])} → <b>{kacis(m['a'])}</b>",
                                          st["sik"]))
    return akis


# ========================================================== ÇALIŞMA KAĞIDI

def kagit_akisi(odev: dict, st: dict) -> list:
    kagit = odev.get("kagit", {})
    akis = kapak(odev, st, "Çalışma Kağıdı")

    # ad-soyad alanı
    akis.append(Table(
        [["Ad Soyad: ......................................................",
          "Tarih: ......................"]],
        colWidths=[11 * cm, 6 * cm],
        style=TableStyle([("FONTNAME", (0, 0), (-1, -1), "DejaVuSans"),
                          ("FONTSIZE", (0, 0), (-1, -1), 10.5),
                          ("TEXTCOLOR", (0, 0), (-1, -1), NAVY),
                          ("BOTTOMPADDING", (0, 0), (-1, -1), 12)])))

    # kural özeti
    if kagit.get("ozet"):
        akis.append(Paragraph("Kural Özeti", st["h1"]))
        for paragraf in kagit["ozet"]:
            akis.append(Paragraph(kacis(paragraf), st["govde"]))

    if kagit.get("kural_kutusu"):
        akis.append(Spacer(1, 0.2 * cm))
        akis.append(Table(
            [[Paragraph(kacis(kagit["kural_kutusu"]), st["kural"])]],
            colWidths=[17 * cm],
            style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f2ecdb")),
                              ("BOX", (0, 0), (-1, -1), 1, ALTIN),
                              ("LEFTPADDING", (0, 0), (-1, -1), 10),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                              ("TOPPADDING", (0, 0), (-1, -1), 8),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 8)])))
        akis.append(Spacer(1, 0.35 * cm))

    for tablo in kagit.get("tablolar", []):
        akis.append(Paragraph(kacis(tablo["baslik"]), st["h2"]))
        sutun_sayisi = len(tablo["headers"])
        akis.append(tablo_ciz(tablo["headers"], tablo["rows"],
                              [17 * cm / sutun_sayisi] * sutun_sayisi))
        akis.append(Spacer(1, 0.35 * cm))

    # alıştırmalar
    if kagit.get("alistirmalar"):
        akis.append(PageBreak())
    for alistirma in kagit.get("alistirmalar", []):
        akis.append(Paragraph(kacis(alistirma["baslik"]), st["h1"]))
        tip = alistirma["tip"]

        if tip == "eslestirme":
            akis.append(Paragraph("Soldaki fiili sağdaki doğru formla eşleştir "
                                  "(harfleri yaz).", st["kucuk"]))
            sol = [kacis(c["sol"]) for c in alistirma["ciftler"]]
            sag = sorted(kacis(c["sag"]) for c in alistirma["ciftler"])
            satirlar = [[f"{n}. {metin}", "____", f"{chr(96 + n)}) {sag[n - 1]}"]
                        for n, metin in enumerate(sol, 1)]
            t = Table(satirlar, colWidths=[6.5 * cm, 1.8 * cm, 6.5 * cm])
            t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DejaVuSans"),
                                   ("FONTSIZE", (0, 0), (-1, -1), 10.5),
                                   ("TEXTCOLOR", (0, 0), (-1, -1), NAVY),
                                   ("TOPPADDING", (0, 0), (-1, -1), 6),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                                   ("ALIGN", (1, 0), (1, -1), "CENTER")]))
            akis.append(t)

        elif tip == "dogru-yanlis":
            akis.append(Paragraph("Doğru ise D, yanlış ise Y yaz.", st["kucuk"]))
            for n, m in enumerate(alistirma["maddeler"], 1):
                akis.append(Paragraph(f"{n}. {kacis(m['q'])} &nbsp;&nbsp; ( ____ )",
                                      st["bosluk_madde"]))

        else:  # bosluk, ceviri ve benzeri: soru + yazma çizgisi
            if tip == "ceviri":
                akis.append(Paragraph("Cümleleri hedef dile çevir.", st["kucuk"]))
            else:
                akis.append(Paragraph("Boşlukları doğru formla doldur.", st["kucuk"]))
            for n, m in enumerate(alistirma["maddeler"], 1):
                akis.append(Paragraph(f"{n}. {kacis(m['q'])}", st["soru"]))
                akis.append(Paragraph("_" * 74, st["kucuk"]))
        akis.append(Spacer(1, 0.4 * cm))

    return akis


# ------------------------------------------------------------------- CLI

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="ödev JSON yolu")
    ap.add_argument("--mode", required=True, choices=["anahtar", "kagit"])
    ap.add_argument("--output", required=True, help="yazılacak PDF yolu")
    args = ap.parse_args()

    try:
        odev = json.loads(Path(args.input).read_text(encoding="utf-8"))
        fontlari_yukle()
    except (OSError, json.JSONDecodeError, FileNotFoundError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1

    if args.mode == "kagit" and not odev.get("kagit"):
        print("HATA: JSON'da 'kagit' bölümü yok — çalışma kağıdı üretilemez.\n"
              "Bkz. references/odev-paketi-spec.md §3", file=sys.stderr)
        return 1

    st = stiller()
    cikti = Path(args.output)
    cikti.parent.mkdir(parents=True, exist_ok=True)

    altbilgi = (f"VaBien Akademi · {odev['konu_baslik']} · {odev['seviye'].upper()}"
                + (" · CEVAP ANAHTARI" if args.mode == "anahtar" else ""))
    doc = belge(cikti, altbilgi)
    akis = anahtar_akisi(odev, st) if args.mode == "anahtar" else kagit_akisi(odev, st)

    try:
        doc.build(akis)
    except Exception as hata:
        print(f"HATA: PDF üretilemedi — {hata}", file=sys.stderr)
        return 1

    print(f"✓ {cikti}  ({args.mode})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
