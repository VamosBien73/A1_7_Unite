# Sonuç Kodu Formatı (v1)

Öğrenci testi bitirince tarayıcı kısa bir kod üretir. Öğrenci kodu öğretmene
gönderir; öğretmen kodu çözdürüp hangi soruların yanlış yapıldığını görür.

**Neden kod?** Sunucu, veritabanı, öğrenci hesabı, internet bağlantısı
gerekmez. Test dosyası bir kez gönderilir, sonuç tek satır metinle döner.
WhatsApp'tan kopyalanabilecek kadar kısadır.

## Şema

```
VB1-ESA2-PIND-32/40-38-043G8224-B0
│   │    │    │     │  │        └─ checksum (2 hane) — yanlış kopyalamayı yakalar
│   │    │    │     │  └────────── yanlışların bitmask'i (Crockford base32)
│   │    │    │     └───────────── harcanan süre (dakika)
│   │    │    └─────────────────── skor / toplam soru
│   │    └──────────────────────── konu kodu (4 hane)
│   └───────────────────────────── dil (ES|IT) + seviye (A1|A2|B1|B2)
└───────────────────────────────── format sürümü
```

Alanlar `-` ile ayrılır. Tüm harfler büyük. Kod içinde boşluk yoktur.

## Alfabe — Crockford base32

```
0123456789ABCDEFGHJKMNPQRSTVWXYZ
```

`I`, `L`, `O`, `U` **yoktur**. Öğrenci kodu elle yazarken `1/I` ve `0/O`
karıştırmasın diye. Kod okunurken küçük harf girilirse büyüğe çevrilir.

## Bitmask

Yanlış yapılan her soru bir bit'tir: **1. soru → en düşük bit**.

- 3, 7 ve 12. sorular yanlışsa → `2^2 + 2^6 + 2^11 = 2116`
- Bu sayı sabit uzunlukta base32'ye çevrilir: `ceil(toplam_soru / 5)` hane
- 40 soruluk test → 8 hane; 20 soruluk test → 4 hane

Sabit uzunluk şart: çözücü hane sayısından soru sayısını doğrular.

> **JS tarafında BigInt zorunlu.** 32'den fazla soru olduğunda `1 << 39`
> JavaScript'in 32-bit bitwise sınırında bozulur. Şablondaki üreteç
> `1n << BigInt(n-1)` kullanır. Bu değiştirilmemeli.

## Konu kodu

4 haneli, büyük harf/rakam. Konu adından türetilir:

| Konu | Kod |
|---|---|
| pretérito indefinido | `PIND` |
| pretérito perfecto | `PPER` |
| subjuntivo presente | `SUBP` |
| por / para | `PORP` |
| gustar y similares | `GUST` |
| passato prossimo | `PPRO` |
| congiuntivo presente | `CONP` |
| imperfetto | `IMPF` |
| articoli / artikeller | `ARTI` |

Listede yoksa: konu adının baş harflerinden 4 hane türet, çakışmayacak şekilde.
Kod **paket klasöründeki dosya adlarıyla birlikte** not edilir ki değerlendirme
sırasında hangi ödeve ait olduğu bulunabilsin.

## Checksum

Kodun son alanı hariç tüm gövde üzerinden:

```
toplam = Σ ord(karakter) × (sıra + 1)
checksum = base32(toplam mod 1024, 2 hane)
```

Tutmuyorsa kod **reddedilir**. Tahmin yürütülmez — öğrenciden kod tekrar istenir.
Bu kasıtlı: eksik kopyalanmış bir koddan üretilen hata analizi yanlış
öğrenciyi yanlış konuya yönlendirir.

## Kullanım

```bash
# üret (test etmek için; normalde tarayıcı üretir)
python3 scripts/sonuc_kodu.py encode --lang es --level a2 --topic PIND \
    --total 40 --wrong 3,7,12,19 --minutes 38

# çöz
python3 scripts/sonuc_kodu.py decode "VB1-ESA2-PIND-36/40-38-043G8224-B0"
```

`decode` çıktısı JSON: `dil, seviye, konu_kodu, skor, toplam, yuzde,
sure_dakika, yanlis_sorular[], dogru_sayisi, yanlis_sayisi`.

## Doğrulanan hatalar

| Durum | Davranış |
|---|---|
| Format tanınmıyor | Hata: beklenen şema gösterilir |
| Checksum tutmuyor | Hata: "kod eksik/yanlış kopyalanmış, tekrar iste" |
| Bitmask uzunluğu soru sayısıyla uyuşmuyor | Hata |
| Bitmask toplam sorunun ötesinde bit içeriyor | Hata |
| Skor, yanlış sayısıyla çelişiyor | Hata |

## Gizlilik

Kod **öğrenci adı içermez**. Sadece skor ve hangi soruların yanlış olduğu
vardır. Kimin gönderdiği WhatsApp mesajından bellidir; koda isim gömmek
gereksiz veri taşımaktır.
