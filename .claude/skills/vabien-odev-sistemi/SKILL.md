---
name: vabien-odev-sistemi
description: "VaBien Akademi için İspanyolca/İtalyanca ÖDEV PAKETİ üretir ve öğrenci sonuçlarını değerlendirir. Tek konudan beş çıktı: öğrenci testi (cevaplar gizli, sonuç kodu üretir), öğretmen cevap anahtarı PDF, basılabilir çalışma kağıdı PDF, 5 güne bölünmüş haftalık plan, veli özeti. Aynı konuyu birden fazla seviye (A1/A2/B1/B2) için paralel varyant olarak üretebilir. İKİNCİ MOD: öğrencinin gönderdiği 'VB1-...' sonuç kodu yapıştırıldığında kodu çözer, hata analizi çıkarır ve öğrenciye özel telafi testi üretir. Kullanıcı 'ödev ver', 'ödev paketi', 'cevap anahtarı', 'çalışma kağıdı', 'haftalık plan', 'A2 ve B1 için ayrı ayrı', 'şu sonucu değerlendir', 'sonuç kodu', 'öğrenci nerede hata yapmış' dediğinde MUTLAKA bu skill'i kullan. Tek bir test/quiz/poster isteniyorsa (paket değil) vabien-test-generator kullanılır."
---

# VaBien Ödev Sistemi

Ödevin tüm döngüsünü yönetir: **üret → dağıt → topla → değerlendir → telafi et**.

Bu skill iki modda çalışır. Önce hangi moddasın onu belirle:

| Mod | Tetikleyici | Ne yapar |
|---|---|---|
| **ÜRETİM** | Konu adı, ders kitabı sayfası, kelime listesi + "ödev" isteği | 5 çıktılık ödev paketi üretir |
| **DEĞERLENDİRME** | `VB1-` ile başlayan bir sonuç kodu yapıştırılır | Kodu çözer, hata analizi + telafi testi üretir |

---

## Sınır: bu skill mi, vabien-test-generator mı?

Bu ikisi karıştırılmamalı.

**`vabien-test-generator` kullan** — kullanıcı şunu istiyorsa:
- Tek bir test/quiz ("subjuntivo testi yap")
- Instagram posteri veya carousel
- Konu anlatımı kılavuzu (tek seviye, tek çıktı seti)

**Bu skill'i (`vabien-odev-sistemi`) kullan** — kullanıcı şunu istiyorsa:
- "Ödev ver", "ödev paketi", "ödev hazırla"
- Cevap anahtarının **ayrı** olması ("öğrenciye cevaplar gitmesin")
- Basılabilir / elle doldurulacak çalışma kağıdı
- Birden fazla seviye için varyant ("A2 ve B1 sınıfına da")
- Haftaya / güne bölünmüş plan
- Bir sonuç kodunun değerlendirilmesi, hata analizi, telafi testi

Şüphedeysen: **çıktı sayısı birden fazlaysa ve öğrenciye/öğretmene ayrı dosya gidiyorsa bu skill.**

---

# MOD 1 — ÜRETİM

## Adım 1: Girdiyi sınıflandır

| Girdi | Ne yap |
|---|---|
| Ders kitabı görseli/PDF (Aula Plus, Aula Internacional, Nuovo Espresso, ECOS…) | Sayfadaki dilbilgisi kuralı, örnek cümleler ve tabloları çıkar; konuyu adlandır |
| Konu ismi ("pretérito indefinido", "passato prossimo") | Konuyu kendi bilginle kapsamlı belirle: kurallar, düzensizler, istisnalar, tipik hatalar |
| Kelime listesi | Anlam alanına göre grupla; kelime odaklı ödev kur |
| Mevcut bir test dosyası (`.html`) | İçindeki `questions` dizisini oku, ödev paketine dönüştür |

## Adım 2: Kullanıcıya sor (zaten söylenmediyse)

**AskUserQuestion ile tek seferde sor** — arka arkaya soru sorma:

1. **Seviye(ler)** — A1 / A2 / B1 / B2. *Birden fazla seçilebilir*; her biri için paralel varyant üretilir.
2. **Soru sayısı** — 20 / 30 / 40 / 50 (varsayılan 30)
3. **Dil** — İspanyolca (varsayılan) / İtalyanca

Teslim tarihi ve sınıf adı sorulmaz; kullanıcı söylerse dosyalara işlenir.

## Adım 3: Süreyi hesapla

`vabien-test-generator` ile aynı formül:

```
süre_dakika = ceil(soru_sayısı × zorluk_çarpanı)   →  5'in katına yuvarla
```

| Zorluk | Çarpan | Örnek konular |
|---|---|---|
| Kolay | 1.0 | artikeller, sayılar, temel kelime, saatler |
| Orta | 1.5 | ser/estar, gustar, reflexive, pretérito perfecto, passato prossimo |
| Zor | 2.0 | subjuntivo, condicional, por/para, estilo indirecto, congiuntivo |

Minimum 15 dk, maksimum 90 dk.

## Adım 4: Önce `odev.json`, sonra çıktılar

Beş çıktının üçü tek bir JSON'dan **script ile** üretilir. HTML ya da PDF'i
elle yazma — şablon ve script zaten doğrulanmış durumda; elle üretim
cevap sızıntısı ve bozuk karakter riskini geri getirir.

**Önce `references/odev-paketi-spec.md` dosyasını oku**, sonra:

### 4a. `odev.json` yaz

Şema `references/odev-paketi-spec.md` içinde; çalışan tam bir örnek için
`assets/ornek-odev.json` dosyasına bak (40 soruluk Pretérito Indefinido A2).
Her sorunun `skill` etiketi ve `exp` açıklaması zorunludur.

### 4b. Doğrula — üretimden önce

```bash
python3 scripts/sonuc_kodu.py check-dagilim odev.json
```

A/B/C/D dağılımını ve etiket eksikliğini denetler. **Kırmızı dönerse
soruları düzelt**, sonra devam et.

### 4c. Üret

```bash
python3 scripts/testi_uret.py --input odev.json --output odev/<slug>/01-ogrenci-testi.html
python3 scripts/odev_pdf.py  --input odev.json --mode anahtar --output odev/<slug>/02-ogretmen-anahtari.pdf
python3 scripts/odev_pdf.py  --input odev.json --mode kagit   --output odev/<slug>/03-calisma-kagidi.pdf
```

`testi_uret.py` kendi doğrulamasını da yapar; hata verirse üretmez.

### 4d. Kalan ikisini yaz

| # | Dosya | Kim için | Nasıl |
|---|---|---|---|
| 4 | `04-haftalik-plan.md` | Öğretmen + öğrenci | `references/haftalik-plan-spec.md` şablonuna göre **sen yaz** |
| 5 | `05-veli-ozeti.txt` | Veli | `references/odev-paketi-spec.md` §5 şablonuna göre **sen yaz** |

Bu ikisi içeriktir, mekanik dönüşüm değil — script yok, sen yazarsın.

Birden fazla seviye istendiyse `references/seviye-farklari.md` dosyasını oku,
**her seviye için ayrı `odev.json` ve ayrı klasör** üret.

## Adım 5: Dosya yerleşimi

Ortama göre kök klasörü seç:

```
/mnt/user-data/outputs/  varsa  → orayı kullan   (claude.ai ortamı)
yoksa                            → ./odev/       (Claude Code ortamı, repo içi)
```

Klasör adı: `[konu-slug]-[seviye]`  → örn. `preterito-indefinido-a2`

```
odev/preterito-indefinido-a2/
├── 01-ogrenci-testi.html
├── 02-ogretmen-anahtari.pdf
├── 03-calisma-kagidi.pdf
├── 04-haftalik-plan.md
└── 05-veli-ozeti.txt
```

Konu-slug Türkçe/İspanyolca özel karakter içermez; boşluklar tire olur (`pretérito indefinido` → `preterito-indefinido`).

Bitince dosyaları kullanıcıya sun: claude.ai ortamında `present_files`, Claude Code ortamında `SendUserFile`.

## Adım 6: Testi bağlantı olarak yayınla

**Öğrenciye `.html` dosyası gönderme.** Telefonda çoğu zaman indirme olarak
gelir ve açılmaz; öğrenci testi çözemez. Testin bir **bağlantısı** olmalı.

```bash
python3 scripts/artifact_uret.py \
    --input odev/<slug>/01-ogrenci-testi.html \
    --output <slug>.artifact.html \
    --title "Passato Prossimo Testi"
```

Sonra bu dosyayı `Artifact` aracıyla yayınla. `--title` kısa ve konuya özgü
bir ad olsun ("Passato Prossimo Testi"); marka adını başlığa ekleme, zaten
sayfanın içinde var.

Yayınlanan sayfa **varsayılan olarak özeldir**. Öğrencilerin çözebilmesi için
kullanıcının sayfadaki paylaşım menüsünden bağlantıyı açması gerekir — bunu
bağlantıyı verirken bir kez hatırlat.

Cevap anahtarı ve çalışma kağıdı PDF olarak kalır; onlar yayınlanmaz.

---

# MOD 2 — DEĞERLENDİRME

Kullanıcı `VB1-` ile başlayan bir kod yapıştırdığında (bir veya birden fazla) bu mod devreye girer.

## Adım 1: Kodu çöz

```bash
python3 scripts/sonuc_kodu.py decode "VB1-ESA2-PIND-24/40-38-K7M3P0Q2-C9"
```

Çıktı JSON: dil, seviye, konu kodu, skor, toplam, süre, **yanlış yapılan soru numaraları**.

Kod bozuksa (checksum tutmuyorsa) script hata verir — kullanıcıya "kod eksik/yanlış kopyalanmış, öğrenciden tekrar iste" de. Kodu tahmin etmeye çalışma.

## Adım 2: Hata analizi

Yanlış soru numaralarını, o ödevin `02-ogretmen-anahtari` içeriğindeki `skill` etiketleriyle eşleştir. Anahtar dosyası elde yoksa kullanıcıdan iste ya da konu kodundan yeniden üret.

Rapor şu formatta olsun:

```
📊 Ayşe — Pretérito Indefinido (A2)
Skor: 24/40 (%60) · Süre: 38 dk

Alt konu bazında:
  ✅ Düzenli fiiller       14/16  (%88)
  ⚠️  Düzensiz fiiller      6/14  (%43)   ← ana sorun
  ✅ Zaman zarfları          4/5   (%80)
  ⚠️  Indefinido/Perfecto    0/5   (%0)   ← hiç oturmamış

Yorum: Düzenli çekimi biliyor, düzensizlerde ve zaman ayrımında takılıyor.
```

## Adım 3: Telafi testi üret

Sadece **zayıf çıkan alt konulardan** 5-10 soruluk mini test üret; aynı `assets/ogrenci-testi-template.html` şablonuyla, dosya adı `telafi-[konu-slug]-[ogrenci].html`.

Telafi testinin soruları orijinal testin **aynısı olmamalı** — aynı kuralı farklı fiiller/cümlelerle ölçmeli.

## Adım 4: Birden fazla kod = sınıf raporu

İkiden fazla kod yapıştırıldıysa tek tek rapor yerine **sınıf tablosu** üret:

```
Öğrenci    Skor    Düzenli  Düzensiz  Zaman
Ayşe       24/40   %88      %43       %0
Mehmet     31/40   %94      %71       %40
...
SINIF ORT. 27/40   %91      %57       %20   ← Düzensiz fiiller + zaman ayrımı tekrar işlenmeli
```

Ve sınıfın tamamı için tek bir telafi ödevi öner.

---

## Kalite kuralları (her iki mod için)

- **Cevap dağılımı dengeli.** A/B/C/D doğru cevap sayıları yaklaşık eşit; her harften en az `toplam/4 - 2`. `scripts/sonuc_kodu.py check-dagilim` ile doğrula — bu adım atlanmaz.
- **Öğrenci testinde cevap görünmez.** `01-ogrenci-testi.html` içinde doğru cevap indeksi bulunur (test çalışsın diye) ama **açıklama metinleri test bitmeden gösterilmez**; cevap anahtarı ayrı PDF'dedir. Öğrencinin kaynak kodu açıp bakması engellenemez — bunu kullanıcıya bir kez hatırlat, abartma.
- **Her yanlış cevabın Türkçe açıklaması var** — sonuç ekranında ve cevap anahtarında.
- **Distraktörler gerçekçi**: öğrencinin yapacağı tipik hatayı yansıtsın (indicativo/subjuntivo karışması, yanlış kişi çekimi, yardımcı fiil seçimi).
- **Her sorunun `skill` etiketi var** — hata analizi buna dayanır. Etiketsiz soru üretme.
- **Türkçe (ş ğ ç ö ü ı İ), İspanyolca (ñ ¿ ¡ á é í ó ú), İtalyanca (à è é ì ò ù) karakterleri** her çıktıda doğru görünmeli. PDF'de DejaVu Sans zorunlu.

## Tasarım

Marka kuralları `vabien-test-generator` skill'indeki `references/design-system.md` ile **aynıdır** — lacivert `#0a1628`, altın `#d4a84b`, Playfair Display + Nunito, PDF'de krem `#faf6ec`. Burada tekrar tanımlanmaz; çelişki olursa design-system.md kazanır.

---

## Üretimden önce kontrol listesi

- [ ] Doğru moddayım (üretim mi, değerlendirme mi)?
- [ ] Seviye + soru sayısı + dil alındı mı (AskUserQuestion, tek seferde)?
- [ ] `references/odev-paketi-spec.md` okundu mu?
- [ ] `odev.json` yazıldı ve `check-dagilim` temiz döndü mü?
- [ ] Çok seviyeli ise `references/seviye-farklari.md` okundu mu?
- [ ] Her sorunun `skill` etiketi var mı?
- [ ] A/B/C/D dağılımı dengeli mi (programatik doğrulandı mı)?
- [ ] Öğrenci testi sonunda sonuç kodu üretiliyor mu?
- [ ] Beş çıktı da üretildi mi?
- [ ] Öğrenci testi bağlantı (Artifact) olarak yayınlandı mı?
- [ ] Karakter setleri doğru görünüyor mu?
- [ ] Dosyalar kullanıcıya sunuldu mu?
