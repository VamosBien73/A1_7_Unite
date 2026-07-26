---
name: vabene-carousel-series
description: VaBene_Campus Instagram için 5 sayfalık vintage İtalyan notebook carousel görsel üretim prompt'ları hazırlar. Her sayfa için ayrı kopyala-yapıştır hazır İngilizce prompt üretir (Midjourney/DALL-E/Ideogram için). Standart yapı: (1) Hook+başlık, (2) Coniugazione/tablo, (3) Quando si usa?, (4) Esempi, (5) Mini Quiz. Tasarım: parşömen krem zemin, yan İtalyan bayrağı şeritleri (sol yeşil, sağ kırmızı), altın spiral cilt, terracotta vintage serif başlıklar, yeşil Türkçe script, Vespa/Duomo/trattoria ikonografi. ÖNEMLİ: SADECE İtalyanca için VaBene_Campus markası ile çalışır. İspanyolca için vabien-test-generator kullanılır. Kullanıcı "il verbo X", "X için carousel", "VaBene için 5 sayfa", "İtalyanca grammer post" ya da İtalyanca konu için carousel/post tasarımı istediğinde MUTLAKA bu skill'i kullan. Format 1080×1350. Çıktı 5 ayrı .txt + caption/hashtag.
---

# VaBene_Campus — Carousel Series

Instagram için 5 sayfalık İtalyanca dilbilgisi carousel'i üretir. Çıktı: her sayfa
için ayrı `.txt` dosyası (Midjourney / DALL·E / Ideogram'a doğrudan yapıştırılır)
ve bir `caption.txt`.

## Marka kuralı

Bu skill **sadece İtalyanca** içerik için, **VaBene_Campus** markasıyla kullanılır.
İspanyolca istenirse bu skill'i kullanma — `vabien-test-generator`'a yönlendir.

## Kullanım

Kullanıcı bir konu verir ("il verbo avere", "passato prossimo", "articoli
determinativi"). Konu belirsizse tek soruyla netleştir, sonra üret.

## Çıktı yapısı

`carousel/<konu-slug>/` altına şu dosyalar yazılır:

| Dosya | Sayfa | İçerik |
|---|---|---|
| `01-hook.txt` | 1 | Hook + başlık — dikkat çeken açılış |
| `02-coniugazione.txt` | 2 | Çekim tablosu |
| `03-quando-si-usa.txt` | 3 | Ne zaman kullanılır — kullanım alanları |
| `04-esempi.txt` | 4 | Örnek cümleler (İtalyanca + Türkçe) |
| `05-quiz.txt` | 5 | Mini quiz — boşluk doldurma |
| `caption.txt` | — | Instagram açıklaması + hashtag seti |

## Görsel kimlik (her prompt'ta birebir tekrarlanır)

- **Format:** 1080×1350 px, dikey 4:5
- **Zemin:** yaşlandırılmış parşömen krem kağıt, ince grenli doku, hafif vintage lekeler
- **Yan şeritler:** sol kenarda dikey yeşil şerit, sağ kenarda dikey kırmızı şerit
  (İtalyan bayrağı), her biri ~40 px
- **Cilt:** üst kenarda altın spiral defter cildi (gold spiral binding)
- **Başlıklar:** terracotta renkli vintage serif (letterpress hissi)
- **Türkçe metin:** yeşil el yazısı (script) fontu
- **İtalyanca metin:** koyu mürekkep serif
- **İkonografi:** vintage Vespa, Duomo silüeti, trattoria tabelası, espresso fincanı,
  İtalya haritası çizimleri — soluk mürekkep illüstrasyon stilinde
- **Alt bilgi:** sağ altta küçük `@VaBene_Campus` imzası

## Prompt yazım kuralları

1. Prompt'lar **İngilizce** yazılır (görsel modeller İngilizce'de daha isabetli).
2. Görselde çıkması istenen metin prompt içinde **tırnak içinde ve birebir** verilir —
   modelin metni doğru yazması için.
3. Her prompt kendi başına eksiksizdir; "önceki sayfayla aynı stil" denmez, stil
   tarifi her dosyada tekrarlanır.
4. Sonda teknik parametreler: `--ar 4:5 --style raw --v 6` (Midjourney kullanıcıları için).
5. Her dosyanın başında `# Sayfa N — <ad>` başlığı ve altında sadece prompt bulunur.

## Caption kuralları

- Türkçe, samimi ve öğretici ton; 2–4 kısa paragraf.
- Sayfa sayfa ne anlatıldığına dair kısa bir liste.
- Sonda soru sorarak etkileşim çağrısı.
- 20–25 hashtag: İtalyanca öğrenimi, dil öğrenimi ve marka etiketleri karışık.
