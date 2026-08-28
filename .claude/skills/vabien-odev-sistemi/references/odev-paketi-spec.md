# Ödev Paketi Şartnamesi

Bir ödev paketi **beş dosyadır**. Hepsi aynı soru havuzundan beslenir ama
farklı kişilere gider. Cevaplar öğrenciye giden dosyalarda görünmez.

```
odev/[konu-slug]-[seviye]/
├── 01-ogrenci-testi.html      → öğrenciye gönderilir (dijital, süreli)
├── 02-ogretmen-anahtari.pdf   → öğretmende kalır
├── 03-calisma-kagidi.pdf      → öğrenciye basılı verilir
├── 04-haftalik-plan.md        → ikisine de
└── 05-veli-ozeti.txt          → veliye (opsiyonel)
```

## Ortak soru veri yapısı

Beş çıktı da tek bir soru dizisinden üretilir. Repodaki mevcut testlerin
şeması korunur, **iki alan eklenir**:

```js
{
  id: 1,
  topic: "pind",                 // üst konu — sonuç ekranı gruplaması
  skill: "duzensiz-fiil",        // ★ YENİ: alt beceri — hata analizi buna dayanır
  level: "a2",                   // ★ YENİ: hangi seviye varyantına ait
  ctx: "La semana pasada",       // opsiyonel bağlam satırı
  text: "Ayer yo ___ al cine.",
  options: ["fui","iba","voy","iré"],
  answer: 0,                     // doğru şıkkın indeksi (0-3)
  exp: "<strong>Fui</strong> — ir fiilinin indefinido 1. tekil formu…"
}
```

`skill` etiketi **zorunludur**. Etiketsiz soru üretilmez; hata analizi
tamamen buna dayanır. Bir testte 3-6 farklı `skill` bulunması idealdir —
daha azı analizi anlamsızlaştırır, daha fazlası her gruba düşen soru
sayısını istatistiksel olarak değersizleştirir.

`level` alanı çok seviyeli paketlerde varyantları ayırt eder.

---

## §1 — `01-ogrenci-testi.html`

`assets/ogrenci-testi-template.html` şablonundan üretilir.

**Test generator'daki testten farkları:**

| | vabien-test-generator | bu paket |
|---|---|---|
| Açıklama gösterimi | Her soruda anında | **Test bitene kadar gizli** |
| Sonuç kodu | Yok | **Var** — bitişte üretilir |
| Yanlış listesi | Sonuçta | Sonuçta (aynı) |

**Neden açıklama gizli?** Ödev ölçme amaçlıdır. Anında açıklama gösterilirse
öğrenci ilk soruda kuralı öğrenip kalan 39 soruyu doğru yapar — ölçüm bozulur.
Açıklamalar test bitince, yanlışlar listesinde toplu gösterilir.

**Zorunlu davranışlar:**
- Üstte sticky geri sayım; süre bitince test kapanır, cevapsızlar yanlış sayılır
- "Testi Bitir" ile erken bitirme
- Soru başına tek seçim, seçim sonrası şıklar kilitlenir (renk verilmez)
- Sonuç ekranı: skor, yüzde, rozet, `skill` bazında dağılım, yanlışların listesi + açıklamaları
- **Sonuç kodu kutusu**: kod + "Kopyala" butonu + "Bu kodu öğretmenine gönder" yazısı
- Tek dosya, harici bağımlılık yok (Google Fonts hariç)

## §2 — `02-ogretmen-anahtari.pdf`

`scripts/odev_pdf.py --mode anahtar` ile üretilir.

İçerik:
1. **Kapak** — konu, seviye, soru sayısı, süre, konu kodu (sonuç kodunda kullanılacak `PIND` gibi)
2. **Hızlı anahtar tablosu** — 1-40 soru numarası → doğru şık harfi, tek sayfada, elle okunabilir
3. **Detaylı anahtar** — her soru: metin, şıklar (doğru olan işaretli), Türkçe açıklama, `skill` etiketi
4. **Beceri haritası** — hangi soru numarası hangi `skill`e ait (hata analizi için tablo)
5. **Sonuç kodu çözme talimatı** — komut satırı örneği ile

Beceri haritası kritik: öğrenci `VB1-...` kodunu gönderdiğinde öğretmen
yanlış soru numaralarını bu tablodan `skill`lere çevirir.

## §3 — `03-calisma-kagidi.pdf`

`scripts/odev_pdf.py --mode kagit` ile üretilir. **Cevap içermez.**

A4 dikey, 2 cm kenar boşluğu, krem zemin. İçerik:
1. **Kural özeti** — konunun 1 sayfalık anlatımı + çekim tablosu
2. **Alıştırma 1: Boşluk doldurma** — elle yazılacak, çizgili boşluklar
3. **Alıştırma 2: Eşleştirme**
4. **Alıştırma 3: Çeviri** (TR→ES/IT)
5. **Alıştırma 4: Doğru/Yanlış**
6. Alt kısımda: ad-soyad ve tarih alanı

Alıştırmalar HTML testin sorularından **farklı** olmalı. Aynı kuralı ölçer
ama aynı cümleyi kullanmaz — yoksa öğrenci ezberler.

## §4 — `04-haftalik-plan.md`

Bkz. `haftalik-plan-spec.md`.

## §5 — `05-veli-ozeti.txt`

Düz metin, 10-15 satır, WhatsApp'tan kopyalanabilir. Dilbilgisi jargonu yok.

```
VaBien Akademi — Haftalık Bilgilendirme

Konu: Geçmiş Zaman (Pretérito Indefinido) — A2
Bu hafta çocuğunuz İspanyolca'da bitmiş geçmiş olayları anlatmayı öğreniyor.
("Dün sinemaya gittim", "Geçen yıl İspanya'ya gittik" gibi.)

Evde nasıl destek olabilirsiniz:
• Çalışma kağıdını her gün 15-20 dk yapması yeterli, uzatmayın
• Cuma günü telefondan bir test çözecek, sonuç kodunu bize gönderecek
• Yanlış yapması normal — bu konu Türkçe'de karşılığı olmadığı için zorlayıcı

Sorularınız için: VaBien Akademi
```

Ton: sakin, suçlayıcı değil, somut. Veliye "çocuğunuz zayıf" denmez;
"şu konu zorlayıcı" denir.

---

## Çok seviyeli üretim

Kullanıcı birden fazla seviye seçtiyse her seviye için ayrı klasör üretilir:

```
odev/preterito-indefinido-a2/   ← 5 dosya
odev/preterito-indefinido-b1/   ← 5 dosya
```

**Ortak kalan:** konu, kelime havuzu, `skill` etiketleri, konu kodu.
**Değişen:** soru zorluğu, cümle uzunluğu, distraktör inceliği, çalışma
kağıdındaki üretim alıştırması. Bkz. `seviye-farklari.md`.

Böylece aynı ünitede farklı sınıflar paralel ilerler; öğretmen tek konu
anlatır, iki farklı ölçüm alır.

---

## Üretim sonrası doğrulama

```bash
python3 scripts/sonuc_kodu.py check-dagilim sorular.json
```

A/B/C/D dağılımını ve `skill` etiketlerinin eksiksizliğini denetler.
**Kırmızı dönerse paket teslim edilmez** — sorular düzeltilip tekrar çalıştırılır.
