const pptxgen = require('pptxgenjs');

const pres = new pptxgen();
pres.layout = 'LAYOUT_16x9'; // 10 x 5.625 in
pres.author = 'VaBene_Campus';
pres.title = 'Il verbo AVERE';

// --- Palette: VaBene vintage Italian ---
const CREAM = 'F4EADA';   // parchment
const CREAM_D = 'EADCC4'; // deeper parchment for cards
const TERRA = 'B85042';   // terracotta — headings
const GREEN = '2C5F2D';   // Italian green — Turkish text
const INK = '2E2A26';     // dark ink — Italian text
const MUTED = '7A6E60';   // captions
const GOLD = 'C49A45';

const SANS = 'Calibri';
const SERIF = 'Bookman Old Style';

// Motif: small tricolor mark, repeated on every slide (bottom-right)
function tricolor(slide, x, y, h) {
  const w = h * 0.30;
  slide.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: GREEN }, line: { width: 0 } });
  slide.addShape(pres.ShapeType.rect, { x: x + w, y, w, h, fill: { color: 'FBF7EF' }, line: { color: 'D8CDB8', width: 0.5 } });
  slide.addShape(pres.ShapeType.rect, { x: x + w * 2, y, w, h, fill: { color: TERRA }, line: { width: 0 } });
}

function base(bg) {
  const s = pres.addSlide();
  s.background = { color: bg || CREAM };
  return s;
}

function footer(slide, dark) {
  tricolor(slide, 8.72, 5.06, 0.20);
  slide.addText('@VaBene_Campus', {
    x: 0.5, y: 5.02, w: 3.2, h: 0.28, margin: 0,
    fontFace: SANS, fontSize: 10, color: dark ? 'C8BCA8' : MUTED, align: 'left',
  });
}

/* ---------------- Slide 1 — Hook ---------------- */
{
  const s = base(INK);

  s.addText('A1 · LEZIONE 1', {
    x: 0.9, y: 1.15, w: 5.6, h: 0.3, margin: 0,
    fontFace: SANS, fontSize: 12, bold: true, charSpacing: 3, color: GOLD,
  });

  s.addText('Il verbo AVERE', {
    x: 0.9, y: 1.55, w: 5.8, h: 0.95, margin: 0,
    fontFace: SERIF, fontSize: 44, bold: true, color: CREAM,
  });

  s.addText('İtalyancanın en çok kullanılan fiili', {
    x: 0.9, y: 2.55, w: 5.8, h: 0.4, margin: 0,
    fontFace: SANS, fontSize: 19, italic: true, color: '9CBF8E',
  });

  s.addText('Sahiplik, açlık, yaş ve geçmiş zaman — hepsi tek fiilde.', {
    x: 0.9, y: 3.08, w: 5.6, h: 0.4, margin: 0,
    fontFace: SANS, fontSize: 14, color: 'BFB4A4',
  });

  // Big display letters as the visual anchor
  s.addShape(pres.ShapeType.roundRect, {
    x: 6.95, y: 1.25, w: 2.35, h: 2.6, rectRadius: 0.16,
    fill: { color: TERRA }, line: { width: 0 },
  });
  s.addText('ho', {
    x: 6.95, y: 1.42, w: 2.35, h: 1.0, margin: 0,
    fontFace: SERIF, fontSize: 54, bold: true, color: 'FBF3E6', align: 'center',
  });
  s.addText('hai · ha', {
    x: 6.95, y: 2.42, w: 2.35, h: 0.42, margin: 0,
    fontFace: SERIF, fontSize: 20, color: 'F2DCC9', align: 'center',
  });
  s.addText('abbiamo\navete · hanno', {
    x: 6.95, y: 2.88, w: 2.35, h: 0.8, margin: 0,
    fontFace: SERIF, fontSize: 15, color: 'E8C9B4', align: 'center', lineSpacing: 20,
  });

  footer(s, true);
}

/* ---------------- Slide 2 — Coniugazione ---------------- */
{
  const s = base();

  s.addText('Coniugazione — Presente', {
    x: 0.5, y: 0.42, w: 6.5, h: 0.6, margin: 0,
    fontFace: SERIF, fontSize: 32, bold: true, color: TERRA,
  });

  const rows = [
    ['io', 'ho', 'ben sahibim'],
    ['tu', 'hai', 'sen sahipsin'],
    ['lui / lei', 'ha', 'o sahip'],
    ['noi', 'abbiamo', 'biz sahibiz'],
    ['voi', 'avete', 'siz sahipsiniz'],
    ['loro', 'hanno', 'onlar sahip'],
  ];

  const top = 1.22, rh = 0.545;
  rows.forEach((r, i) => {
    const y = top + i * rh;
    s.addShape(pres.ShapeType.roundRect, {
      x: 0.5, y, w: 5.55, h: 0.46, rectRadius: 0.06,
      fill: { color: i % 2 === 0 ? CREAM_D : 'EFE4D0' }, line: { width: 0 },
    });
    s.addText(r[0], {
      x: 0.72, y, w: 1.35, h: 0.46, margin: 0, valign: 'middle',
      fontFace: SANS, fontSize: 14, color: MUTED,
    });
    s.addText(r[1], {
      x: 2.05, y, w: 1.75, h: 0.46, margin: 0, valign: 'middle',
      fontFace: SERIF, fontSize: 18, bold: true, color: INK,
    });
    s.addText(r[2], {
      x: 3.85, y, w: 2.1, h: 0.46, margin: 0, valign: 'middle',
      fontFace: SANS, fontSize: 13, italic: true, color: GREEN,
    });
  });

  // Pronunciation callout
  s.addShape(pres.ShapeType.roundRect, {
    x: 6.4, y: 1.22, w: 3.1, h: 2.5, rectRadius: 0.14,
    fill: { color: TERRA }, line: { width: 0 },
  });
  s.addText('Attenzione!', {
    x: 6.68, y: 1.44, w: 2.6, h: 0.42, margin: 0,
    fontFace: SERIF, fontSize: 21, bold: true, color: 'FBF3E6',
  });
  s.addText('La H non si pronuncia mai.', {
    x: 6.68, y: 1.92, w: 2.6, h: 0.62, margin: 0,
    fontFace: SANS, fontSize: 15, italic: true, color: 'F7E4D2',
  });
  s.addText('H harfi asla okunmaz. "ho" → o,\n"hanno" → anno diye okunur.', {
    x: 6.68, y: 2.58, w: 2.6, h: 0.9, margin: 0,
    fontFace: SANS, fontSize: 13, color: 'F0D5C0', lineSpacing: 19,
  });

  s.addText('Yalnızca 4 biçimde H vardır: ho, hai, ha, hanno.', {
    x: 6.4, y: 3.86, w: 3.1, h: 0.5, margin: 0,
    fontFace: SANS, fontSize: 12, color: MUTED,
  });

  footer(s);
}

/* ---------------- Slide 3 — Quando si usa ---------------- */
{
  const s = base();

  s.addText('Quando si usa?', {
    x: 0.5, y: 0.42, w: 6.0, h: 0.6, margin: 0,
    fontFace: SERIF, fontSize: 32, bold: true, color: TERRA,
  });
  s.addText('Avere fiilinin dört temel kullanım alanı', {
    x: 0.5, y: 1.0, w: 6.0, h: 0.32, margin: 0,
    fontFace: SANS, fontSize: 14, italic: true, color: GREEN,
  });

  const uses = [
    ['1', 'Possesso', 'Ho una casa a Roma.', 'Sahiplik bildirir'],
    ['2', 'Sensazioni', 'Ho fame, ho sete, ho freddo.', 'Açlık, susuzluk, üşüme'],
    ['3', 'Età', 'Ho venticinque anni.', 'Yaş söylerken'],
    ['4', 'Ausiliare', 'Ho mangiato la pizza.', 'Geçmiş zamanda yardımcı fiil'],
  ];

  uses.forEach((u, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 4.63;
    const y = 1.52 + row * 1.72;

    s.addShape(pres.ShapeType.roundRect, {
      x, y, w: 4.37, h: 1.5, rectRadius: 0.12,
      fill: { color: CREAM_D }, line: { width: 0 },
    });
    s.addShape(pres.ShapeType.ellipse, {
      x: x + 0.24, y: y + 0.26, w: 0.5, h: 0.5,
      fill: { color: GREEN }, line: { width: 0 },
    });
    s.addText(u[0], {
      x: x + 0.24, y: y + 0.26, w: 0.5, h: 0.5, margin: 0, valign: 'middle',
      fontFace: SERIF, fontSize: 20, bold: true, color: 'F4EADA', align: 'center',
    });
    s.addText(u[1], {
      x: x + 0.9, y: y + 0.22, w: 3.3, h: 0.34, margin: 0,
      fontFace: SERIF, fontSize: 17, bold: true, color: TERRA,
    });
    s.addText(u[2], {
      x: x + 0.9, y: y + 0.58, w: 3.3, h: 0.34, margin: 0,
      fontFace: SANS, fontSize: 14, color: INK,
    });
    s.addText(u[3], {
      x: x + 0.9, y: y + 0.94, w: 3.3, h: 0.32, margin: 0,
      fontFace: SANS, fontSize: 12, italic: true, color: GREEN,
    });
  });

  footer(s);
}

/* ---------------- Slide 4 — Esempi ---------------- */
{
  const s = base();

  s.addText('Esempi', {
    x: 0.5, y: 0.42, w: 4.0, h: 0.6, margin: 0,
    fontFace: SERIF, fontSize: 32, bold: true, color: TERRA,
  });
  s.addText('Günlük hayattan beş cümle', {
    x: 0.5, y: 1.0, w: 4.5, h: 0.32, margin: 0,
    fontFace: SANS, fontSize: 14, italic: true, color: GREEN,
  });

  const ex = [
    ['Ho un fratello e due sorelle.', 'Bir erkek kardeşim ve iki kız kardeşim var.'],
    ['Hai una penna, per favore?', 'Bir kalemin var mı, lütfen?'],
    ['Marco ha sempre fame.', 'Marco’nun karnı hep açtır.'],
    ['Abbiamo una Vespa rossa.', 'Kırmızı bir Vespa’mız var.'],
    ['Loro hanno molti amici a Milano.', 'Onların Milano’da çok arkadaşı var.'],
  ];

  const top = 1.5, rh = 0.73;
  ex.forEach((e, i) => {
    const y = top + i * rh;
    s.addShape(pres.ShapeType.roundRect, {
      x: 0.5, y, w: 9.0, h: 0.63, rectRadius: 0.09,
      fill: { color: CREAM_D }, line: { width: 0 },
    });
    s.addShape(pres.ShapeType.ellipse, {
      x: 0.74, y: y + 0.245, w: 0.14, h: 0.14,
      fill: { color: TERRA }, line: { width: 0 },
    });
    s.addText(e[0], {
      x: 1.05, y: y + 0.05, w: 4.15, h: 0.53, margin: 0, valign: 'middle',
      fontFace: SERIF, fontSize: 16, bold: true, color: INK,
    });
    s.addText(e[1], {
      x: 5.3, y: y + 0.05, w: 3.95, h: 0.53, margin: 0, valign: 'middle',
      fontFace: SANS, fontSize: 13, italic: true, color: GREEN,
    });
  });

  footer(s);
}

/* ---------------- Slide 5 — Mini Quiz ---------------- */
{
  const s = base(INK);

  s.addText('Mini Quiz', {
    x: 0.5, y: 0.45, w: 5.0, h: 0.6, margin: 0,
    fontFace: SERIF, fontSize: 32, bold: true, color: 'F0C9A0',
  });
  s.addText('Boşlukları doldur — cevaplar en altta.', {
    x: 0.5, y: 1.03, w: 5.5, h: 0.32, margin: 0,
    fontFace: SANS, fontSize: 14, italic: true, color: '9CBF8E',
  });

  const qs = [
    ['1.', 'Io ______ ventidue anni.'],
    ['2.', 'Tu ______ una macchina nuova?'],
    ['3.', 'Noi ______ fame!'],
    ['4.', 'Loro ______ due gatti.'],
  ];

  const top = 1.6, rh = 0.72;
  qs.forEach((q, i) => {
    const y = top + i * rh;
    s.addShape(pres.ShapeType.roundRect, {
      x: 0.5, y, w: 5.9, h: 0.6, rectRadius: 0.09,
      fill: { color: '3C3630' }, line: { width: 0 },
    });
    s.addText(q[0], {
      x: 0.76, y, w: 0.4, h: 0.6, margin: 0, valign: 'middle',
      fontFace: SANS, fontSize: 13, bold: true, color: GOLD,
    });
    s.addText(q[1], {
      x: 1.2, y, w: 5.0, h: 0.6, margin: 0, valign: 'middle',
      fontFace: SERIF, fontSize: 16, color: 'F1E7D6',
    });
  });

  s.addShape(pres.ShapeType.roundRect, {
    x: 6.75, y: 1.6, w: 2.75, h: 2.32, rectRadius: 0.14,
    fill: { color: GREEN }, line: { width: 0 },
  });
  s.addText('Risposte', {
    x: 7.0, y: 1.8, w: 2.3, h: 0.4, margin: 0,
    fontFace: SERIF, fontSize: 19, bold: true, color: 'EFF5E8',
  });
  s.addText([
    { text: '1. ho', options: { breakLine: true } },
    { text: '2. hai', options: { breakLine: true } },
    { text: '3. abbiamo', options: { breakLine: true } },
    { text: '4. hanno', options: {} },
  ], {
    x: 7.0, y: 2.28, w: 2.3, h: 1.45, margin: 0,
    fontFace: SANS, fontSize: 15, color: 'DCEBD2', lineSpacing: 25,
  });

  s.addText('Kaç doğru yaptın? Yorumlara yaz — bir sonraki konu: il verbo essere.', {
    x: 0.5, y: 4.52, w: 9.0, h: 0.34, margin: 0,
    fontFace: SANS, fontSize: 13, italic: true, color: 'BFB4A4',
  });

  footer(s, true);
}

const out = process.argv[2] || 'il-verbo-avere.pptx';
pres.writeFile({ fileName: out }).then(() => console.log('written:', out));
