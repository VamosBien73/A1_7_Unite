# Haftalık Plan Şartnamesi

`04-haftalik-plan.md` dosyası, ödev paketini **5 güne bölerek** öğrencinin
tek oturumda 40 soru çözüp unutmasını engeller. Aralıklı tekrar (spaced
repetition) mantığıyla kurulur.

## Yapı

```markdown
# [Konu] — Haftalık Çalışma Planı ([Seviye])

**Toplam süre:** haftada ~[X] dakika · günde 15-25 dk
**Teslim:** [gün] — öğrenci sonuç kodunu gönderir

---

## Pazartesi — Tanışma
- 📖 Çalışma kağıdının 1. bölümünü oku (kural + tablo)
- ✍️ Alıştırma 1'i yap (boşluk doldurma, 8 madde)
- ⏱️ ~20 dk

## Salı — Pekiştirme
...
```

## Beş günün rolleri

| Gün | Rol | İçerik |
|---|---|---|
| **1. gün** | Tanışma | Kuralı oku, tabloyu incele, en kolay alıştırma |
| **2. gün** | Pekiştirme | Kuralın ana gövdesi + orta zorlukta alıştırma |
| **3. gün** | İstisna | Düzensizler, istisnalar, tuzaklar |
| **4. gün** | Üretim | Öğrenci kendi cümlelerini kurar (çeviri / serbest yazma) |
| **5. gün** | Ölçme | `01-ogrenci-testi.html` çözülür, sonuç kodu gönderilir |

1-4. günler **çalışma kağıdından** beslenir (basılı, elle yazılır).
5. gün **HTML testtir** (dijital, süreli, kod üretir).

## Kurallar

- Günlük yük **15-25 dakikayı geçmez.** Aşıyorsa alıştırmayı böl, güne ekleme yapma.
- Her günün **tek bir odağı** vardır. "Hem düzensizler hem zaman zarfları" olmaz.
- 3. gün en zor gündür — istisnalar oraya toplanır, çünkü ilk iki gün zemin kurulmuştur.
- 5. gün yeni bilgi verilmez, sadece ölçülür.
- Hafta sonu boş bırakılır. Öğrenci telafi edecekse orada eder.

## Kısa hafta

Kullanıcı "3 güne sığdır" derse: 1+2 birleşir, 3 kalır, 4+5 birleşir.
Rol sırası korunur — ölçme daima sonda.

## Çok seviyeli paketlerde

Her seviyenin kendi planı olur. A1 planında 4. gün (üretim) **çeviriye**,
B2 planında **serbest paragraf yazmaya** dönüşür. Bkz. `seviye-farklari.md`.
