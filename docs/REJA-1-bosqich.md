# 1-bosqich rejasi: hujjat yadrosi

Holat (2026-12-24): **kod qismi tayyor.** Qabul mezonlari bo‘yicha:

| Mezon | Natija |
|---|---|
| 20 ta mavzu 6 ta theme'da matn toshmasdan | ✅ 120 taqdimot, 948 slayd, 0 muammo |
| o‘, g‘ va kirill harflari buzilmaydi | ✅ avtomatik va ko‘z bilan |
| Barcha slaydlar PNG da ko‘rilgan | ✅ |
| pytest | ✅ 217 ta |
| PowerPoint, Google Slides va telefonda ochilishi | ⏳ qo‘lda tekshirilmagan |
| Haqiqiy Gemini bilan sinov va tannarx | ⏳ kalit kutilmoqda |

Qarorlar:
- AI provayder: **Gemini** (egasi tanladi). Kalit oxirida `.env` ga yoziladi, adapter provayderdan mustaqil qoladi.
- Sig‘magan matn: avval qisqartirish, keyin ko‘pi bilan +2 slayd, narx o‘zgarmaydi.
- Sarlavha o‘z shriftimizda, asosiy matn PowerPoint shriftida.
- Birinchi taqdimot bepul: 10 slaydgacha, oddiy dizayn.
- Eski FastAPI kodi `archive/` da.

Rejadan farqlar:
- Manrope, JetBrains Mono va Unbounded'da Қ, Ғ, Ҳ harflari yo‘q. O‘rniga Golos Text, IBM Plex Mono va Geologica olindi. Prototipdagi preview'larda hali eski shriftlar.
- PDF tayyor bo‘lgach har harfning o‘z joyi ichida turgani alohida tekshiriladi (`renderer/checks.py`).
- Rasmli slaydni AI o‘zi tanlamaydi: rasm faqat litsenziyasi bor manbadan olinadi, bu manba hali tanlanmagan.
- Titul uchun ikkita tayyor kompozitsiya bor (`title`, `title_long`): talabaning mavzusini qisqartirib bo‘lmaydi. Jadvalda ikkita tayyor o‘lcham bor (19 va 15 pt).
- 4 ustunli jadvalda katak limiti 28 belgi, 2–3 ustunlida 40. Grafik birligi 40 belgi.
- LibreOffice "table" nomli layoutning fonini yo‘qotadi, shuning uchun layout nomlari `yopdim_` bilan boshlanadi.
- Django hozircha faqat CLI uchun ishlatiladi. `Theme` modeli baza bilan birga qo‘shiladi.

## Papkalar

```text
startup/
  backend/
    config/                 Django sozlamalari
    apps/
      core/                 umumiy narsalar
      decks/
        schema.py           slayd JSON sxemasi (Pydantic)
        services.py         biznes mantiq
        renderer/           pptx.py, pdf.py, preview.py, checks.py
        ai/                 base.py (interfeys), claude.py, fake.py, prompts/
        management/commands/render_deck.py
        models.py           faqat Theme
    themes/
      akademik_01/          template.pptx, theme.json, preview/, LICENSES.md
      minimal_01/  tech_01/  tabiat_01/  tarixiy_01/  ijodiy_01/
    tests/
      fixtures/             20 ta mavzu (deck.json)
  miniapp/  bots/           2-bosqich
  prototype/                dizayn manbasi
```

1-bosqichda bazada faqat `Theme` modeli kerak. Buyurtma, to‘lov va obuna modellari 2–3-bosqichda qo‘shiladi.

## Slayd sxemasi: 12 ta layout

Limitlar boshlang‘ich, har theme `theme.json` da kamaytirishi mumkin, oshira olmaydi.

| Layout | Maydonlar va belgi limiti |
|---|---|
| `title` | title 90, subtitle 120 |
| `agenda` | title 60, items 3–8 × 60 |
| `section` | number, title 70, text 120 |
| `text` | title 70, items 2–5 × 110 |
| `two_column` | title 70, 2 × (heading 35, items 2–4 × 60) |
| `image_text` | title 70, image, text 260 |
| `table` | title 70, 2–4 ustun, 2–6 qator, katak 40 |
| `chart` | title 70, turi (bar, line, pie), 2–6 nuqta, nomi 24, manba 120 |
| `comparison` | title 70, 2 tomon (nomi 30), 2–4 mezon × 45 |
| `timeline` | title 70, 3–5 bosqich (vaqt 16, matn 70) |
| `quote` | matn 220, muallif 60, manba majburiy |
| `summary` | title 60, items 2–4 × 100 |

Hammasida `notes` (600 belgi) bor.

Sxemadan tashqari tekshiruvlar:
- ketma-ket 3 ta bir xil layout bo‘lmaydi
- `chart` va `quote` manbasiz qabul qilinmaydi, tasdiqlanmagan raqam `[manba kerak]` bo‘ladi

## Renderer

`deck.json + theme → PPTX → PDF → PNG`

1. Matn `template.pptx` dagi nomlangan placeholder'ga yoziladi. Jadval va grafik PowerPoint obyekti bo‘ladi.
2. Matn haqiqiy shrift bilan o‘lchanadi. Sig‘masa shrift kichraymaydi: AI qisqartiradi yoki slayd bo‘linadi.
3. LibreOffice PDF chiqaradi, PDF dan PNG olinadi.
4. Avtomatik tekshiruv: slaydlar soni, bo‘sh placeholder, toshish, shrift almashib qolmagani.

## AI adapter

Ikki alohida chaqiriq: `make_outline()` va `make_slides()`. Javob sxemaga tushmasa 2 marta qayta so‘raladi. Testlarda haqiqiy AI chaqirilmaydi.

## Ish tartibi

| № | Natija | Tekshirish |
|---|---|---|
| 1 | Sxema va 20 ta sinov mavzusi (lotin, kirill, rus, ingliz) | pytest |
| 2 | Bitta theme to‘liq: Tabiat 01, 12 ta layout | PNG ni ko‘zdan kechirish |
| 3 | Qolgan 5 ta theme | PNG |
| 4 | AI adapter | soxta javoblar bilan pytest |
| 5 | 20 mavzu × 6 theme = 120 ta taqdimot | avtomatik va ko‘z bilan |

2-qadamdan keyin to‘xtab, Tabiat 01 ni ko‘rsataman: qolganlariga xato ko‘chmaydi.

## Kerak bo‘ladigan kutubxonalar

TZ da bor: Django, DRF, python-pptx, LibreOffice.
TZ da yo‘q, ruxsat kerak: `pydantic` (promptda bor), `Pillow` (matn o‘lchash), `pypdfium2` (PDF → PNG), `pytest-django`, tanlangan AI ning SDK si.

## Topilgan ziddiyatlar

| № | Ziddiyat | Taklifim |
|---|---|---|
| 1 | Slayd soni aniq (5–30), lekin sig‘magan slayd ikkiga bo‘linadi | Avval qisqartirish. Bo‘linsa, ko‘pi bilan +2 slayd, narx o‘zgarmaydi |
| 2 | Theme o‘z shriftida, lekin PPTX boshqa kompyuterda ham buzilmasligi kerak | Asosiy matn PowerPoint'da bor shriftda. Sarlavha o‘z shriftida, zaxirasi bilan ham sig‘ishi tekshiriladi |
| 3 | Avval "birinchi taqdimot bepul" deyilgan, yangi TZ da yo‘q | Egasi hal qiladi |
| 4 | Logotip ko‘k, yangi urg‘u rangi yashil-moviy | ✅ `#0B7A6B` ga o‘tkazildi, ko‘k nusxasi `brand/kok-variant/` da |
| 5 | Kurs ishida 3 ta jadval va 3 ta grafik shart, statistika to‘qish taqiqlangan | Raqam topilmasa sxema yoki `[manba kerak]`. 4-bosqichdan oldin hal qilinadi |

## Savollar

1. Ziddiyatlar jadvalidagi 1- va 2-taklifga rozimisiz?
2. Birinchi taqdimot bepul qoladimi?
3. ✅ AI provayder: Gemini.
4. Avvalgi `api/` va `web/` papkalari (FastAPI, eski TZ bo‘yicha) `archive/` ga ko‘chirilsinmi? Yangi stack Django, ular ishlatilmaydi.
5. Shrift fayllarini Google Fonts'dan yuklab olishga ruxsatmi? Ro‘yxat: Source Serif 4, Manrope, IBM Plex Sans, JetBrains Mono, Nunito, Forum, Lora, Unbounded. Har birining litsenziyasi va o‘, g‘, kirill harflari yuklangandan keyin tekshiriladi.
