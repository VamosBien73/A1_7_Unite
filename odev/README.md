# Ödev paketleri

Bu klasör `vabien-odev-sistemi` skill'inin ürettiği ödev paketlerini içerir.
Her alt klasör bir konu + seviye kombinasyonudur.

## Bir paket neyden oluşur?

| Dosya | Kim için |
|---|---|
| `odev.json` | Kaynak veri — diğer dosyalar bundan üretilir |
| `01-ogrenci-testi.html` | Öğrenci · süreli, tek dosya, sonunda sonuç kodu verir |
| `02-ogretmen-anahtari.pdf` | Öğretmen · cevaplar, açıklamalar, beceri haritası |
| `03-calisma-kagidi.pdf` | Öğrenci · basılıp elle doldurulur, cevap içermez |
| `04-haftalik-plan.md` | 5 güne bölünmüş çalışma programı |
| `05-veli-ozeti.txt` | Veliye gönderilecek kısa bilgi notu |

## Paketi yeniden üretmek

```bash
S=.claude/skills/vabien-odev-sistemi
python3 $S/scripts/sonuc_kodu.py check-dagilim odev/<klasör>/odev.json
python3 $S/scripts/testi_uret.py --input odev/<klasör>/odev.json --output odev/<klasör>/01-ogrenci-testi.html
python3 $S/scripts/odev_pdf.py  --input odev/<klasör>/odev.json --mode anahtar --output odev/<klasör>/02-ogretmen-anahtari.pdf
python3 $S/scripts/odev_pdf.py  --input odev/<klasör>/odev.json --mode kagit   --output odev/<klasör>/03-calisma-kagidi.pdf
```

Gereken: Python 3.11+, `reportlab`, DejaVu Sans fontları.

## Öğrenci sonucunu değerlendirmek

Öğrenci testi bitirince `VB1-` ile başlayan bir kod gönderir:

```bash
python3 .claude/skills/vabien-odev-sistemi/scripts/sonuc_kodu.py decode "VB1-ESA2-PIND-30/40-38-J9821224-PQ"
```

Çıkan `yanlis_sorular` listesini cevap anahtarındaki **Beceri Haritası**
tablosuyla eşleştir; hangi alt konunun çalışılması gerektiği oradan okunur.
