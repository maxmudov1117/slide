# MVP holati, 2026-12-24

Manba: [TZ-MVP.md](TZ-MVP.md). Hammasi kompyuterda, sinov rejimida tekshirilgan: AI o‘rnida namuna matn, Telegram o‘rnida taqlid. Haqiqiy Telegram, Gemini va server hali ulanmagan.

## Qabul ssenariylari (TZ 13)

| № | Natija | Qanday tekshirildi |
|---|---|---|
| T1 To‘liq yo‘l | o‘tdi | avtomatik test (haqiqiy LibreOffice, PPTX va PDF) va ilovada bosib chiqish; fayl Telegram’ga yuborilishi taqlid bilan |
| T2 Ikki operator birdan | o‘tdi | ikki oqim bir vaqtda, bitta generatsiya |
| T3 Ikki marta checkout | o‘tdi | ketma-ket va bir vaqtda, bitta to‘lov |
| T4 Mijoz summani o‘zgartiradi | o‘tdi | karta faqat bazadan oladi |
| T5 Boshqaning buyurtmasi | o‘tdi | 9 ta yo‘lning hammasi 404 |
| T6 Soxta yoki eski initData | o‘tdi | 401 |
| T7 AI 3 marta xato JSON | o‘tdi | failed, mijoz va operatorga xabar |
| T8 48 soat va tiklash | o‘tdi | expired, keyin o‘sha narxda |
| T9 Worker o‘chadi | o‘tdi | avtomatik test va ishlab turgan tizimda worker’ni o‘chirib: 6 daqiqada o‘zi tikladi, fayl bitta |
| T10 Bot bloklangan | o‘tdi | fayl ilovadan yuklanadi (taqlid bilan) |
| T11 30 slayd, uzun kirill | o‘tdi | avtomatik test; undan tashqari 120 ta taqdimot, 948 slayd, muammo 0 |
| T12 20 ta buyurtma birdan | qisman | 20/20 tayyor, 9 soniya. Namuna AI bilan; haqiqiy AI sekinroq, qayta o‘lchanadi |

Boshqa tekshiruvlar: server 1533 ta test, ilova yo‘li 101/101, 512 ta ko‘rinish (128 tasi 200% matnda) (uch til, yorug‘ va qorong‘i) muammosiz, zaxira nusxa olinib tiklab ko‘rildi, `scripts/check.sh` yashil.

## Hali tekshirilmagan

- Haqiqiy Telegram: iPhone, Android, Telegram Desktop, ikkala bot.
- Haqiqiy Gemini: matn sifati, narxi va vaqti.
- Fayl PowerPoint va Google Slides’da ochilishi (faqat LibreOffice’da ko‘rildi).
- Haqiqiy server, HTTPS, boshqa serverga zaxira. Staging hali yo‘q, shuning uchun TZ bo‘yicha MVP hali rasman qabul qilingan emas.

## TZ’dan ataylab farq qilgan joylar

| TZ | Qilingani | Sabab |
|---|---|---|
| Titul uchun F.I.Sh., OTM, guruh so‘raladi | ilova so‘ramaydi (API’da joyi bor) | egasining aytgani |
| Narx: slaydlar oralig‘i uchun bitta summa | har slayd 700 so‘m; oraliqli narx ham admin’da ishlaydi | egasining aytgani |
| Navbatdagi ekranda tugma yo‘q | “Bosh sahifaga qaytish” yordamchi tugmasi bor | brauzer va Telegram Desktop’da qulay |
| Hamma buyurtma pullik | birinchi taqdimot (10 slaydgacha, oddiy dizayn, bir Telegram akkauntga bir marta) bepul tayyorlanadi, lekin faqat **ko‘riladi**: har slayd ustida “Yopdim” belgisi, fayl serverdan chiqmaydi va bot ham yubormaydi. “Faylni ochish” bosilib to‘lov tasdiqlansa (yoki balans, obuna), o‘sha slaydlarning toza fayli darrov ochiladi. Xato bo‘lsa, mijoz o‘zi bepul qayta boshlaydi | egasining aytgani, 2026-12-25 |
| Balans yo‘q | mijozning balansi bor: 5 000–1 000 000 so‘m, admin tasdig‘i bilan to‘ladi, yetsa buyurtma adminsiz, bitta bosish bilan undan to‘lanadi. Undan to‘langan buyurtma puli balansga qaytadi. Puli bor hisob o‘chirilmaydi, avval operator admin botda qaytaradi | egasining aytgani |
| Kurs ishi “Tez orada” | to‘liq ishlaydi: kurs ishi, mustaqil ish va loyiha ishi, 10–80 bet, Word yoki PDF, [KURS-ISHI-SHABLONI.txt](KURS-ISHI-SHABLONI.txt) bo‘yicha. Har bet 1 000 so‘m (egasi tasdiqlagan). Titul ma’lumoti faqat shu yerda so‘raladi, AI’ga yuborilmaydi | egasining aytgani |
| Shablon: haqiqiy manbalar | talabaning ro‘yxati bo‘lsa, aynan o‘sha; bo‘lmasa Crossref ochiq ilmiy bazasidan haqiqiy nashrlar (muallif, jurnal, DOI). Snoska “Qarang: …” ko‘rinishida, chunki AI maqolani o‘qimagan. AI manba matnini o‘zi yozmaydi; bazaga faqat mavzu yuboriladi | soxta manba talabaga zarar qiladi |
| Shablon: chap hoshiya 3 sm, bet soni 25/30/35/40 | 2,5 sm; 10 dan 80 gacha istalgan son | egasining aytgani |
| Shablon: ilovalar | faqat talaba ilovada nima bo‘lishini yozsa chiqadi, bo‘sh qatorlarsiz | egasining aytgani |
| Shablon: taqriz va topshiriq varaqasi | qilinmagan. Taqrizni rahbar o‘zi yozadi | rahbar nomidan matn to‘qilmaydi |
| CI | `scripts/check.sh` bitta buyruq | GitHub ishlatilmaydi |
| Bot kutubxonasi | kutubxonasiz, to‘g‘ridan-to‘g‘ri Bot API | ikki bot uchun yetarli, kod kam |

## Kurs ishi (4-bosqich)

Manba: [TZ-KURS-ISHI.docx](TZ-KURS-ISHI.docx) va [KURS-ISHI-SHABLONI.txt](KURS-ISHI-SHABLONI.txt).

Olindi: manbalar to‘lovdan oldin havolasi bilan ko‘rinadi va olib tashlanadi, kam topilsa ogohlantiradi; talaba materiali (3 ta PDF/DOCX, faqat matni saqlanadi); atamalar kelishib olinadi, 2-bob 1-bobni hisobga oladi, kirish oxirida, xulosada har vazifaga javob; “[manba kerak]” sariq; tekshirish ro‘yxati; PDF bilan Word nusxasi; 7 kunda 3 ta bandni bepul qayta yozish (muvaffaqiyatsiz bo‘lsa eski fayl qoladi); birinchi 50 ta ishni operator ko‘radi (Boshqaruv → Sozlamalar, 0 = o‘chirish; botda /tekshiruv); bir guruhda bir xil mavzuga boshqa misollar; so‘rovnoma va tajriba natijasi to‘qilmaydi.

Egasining oldingi qarori ustun bo‘lgan joylar: chap hoshiya 2,5 sm (TZ’da 3,0), hajm 10–80 bet istalgan son (TZ’da 25/30/35/40), obunaga kurs ishi kirmaydi (TZ’da Standart 30, Pro 80 bet), mustaqil ish ham bor.

Olinmadi: snoskani maqola matni bilan solishtirish (bazada ko‘pincha faqat nomi bor, shuning uchun “Qarang: …”); Lex.uz va Stat.uz’dan avtomatik qidirish (ikki hujjat qo‘lda tekshirilgan); ichki manbalar bazasi; kodni ishga tushirib ko‘rish (matnda “ishga tushirilmagan” deyiladi); matn o‘xshashligi foizi; virus skaneri (fayl ochilmaydi, matni o‘qilib darrov o‘chiriladi); mavzuni toraytirish varianti; bo‘sh taqriz blanki.

Ochiq shart: 10 ta sinov ishining manbalarini odam ochib ko‘rishi va har sohadan bittasini o‘qituvchi o‘qishi kerak. Bu haqiqiy AI ulangach qilinadi.

## Obuna (3-bosqich)

Manba: [TZ-OBUNA.docx](TZ-OBUNA.docx). O1–O14 ssenariylari avtomatik testda o‘tdi. Hozir faqat sinov rejimida ko‘rinadi; sotuvga Boshqaruv → Sozlamalar → “obuna sotuvda” bilan chiqadi. Narxlar namuna: 30 slayd 18 000, 60 slayd 33 000, 120 slayd 60 000 so‘m. TZ’dagi boshlash sharti (50 ta to‘langan buyurtma, o‘lchangan tannarx) hali bajarilmagan.

TZ’dan farqi (egasi tasdiqlagan):

| Mavzu | Qilingani |
|---|---|
| Buyurtmani bekor qilish | yangi “Bekor qilindi” holati, faqat obunadan to‘langan buyurtma uchun |
| Xato buyurtma | mijoz o‘zi qayta boshlaydi; 24 soatda hal bo‘lmasa, slaydlar o‘zi qaytadi |
| Tayyor fayl sifatsiz | operator “Slaydlarni qaytarish”ni bosadi, bir buyurtmaga bir marta |
| Davr tugagandan keyin qaytish | slaydlar puli balansga tushadi |
| Qo‘shimcha limit | baza cheklovi uni hisobga oladi |
| Muddati o‘tgan so‘rov | qayta ochilmaydi, yangi so‘rov yangi narxda |
| Balans | obuna undan bir bosishda olinadi, qaytgan pul ham unga tushadi |
| Tartib | avval obuna, keyin bepul ko‘rish, keyin pul (obunachiga belgili ko‘rish emas, darrov fayl beriladi) |
| “Yopdim” yozuvi | obunadan qilingan taqdimotda yo‘q |
| Kurs ishi | obunaga kirmaydi, ekranda yozilgan |
| Kunlik reja | obunachiga 15 ta, boshqalarga 5 ta |
| Limit | 30, 60, 120 slayd; “tezkor navbat” yo‘q |
| Ma’lumot modeli | narx va huquqlar JSON emas, ustunlarda; to‘lov obuna yozuvining o‘zida, Payment o‘zgarmadi |

Hali yo‘q: 24 soatdan keyin qisman pul qaytarish (superadmin balans orqali qo‘lda hal qiladi), guruhli chiqarish (10 ta mijozga).

## Egasidan kerak

1. To‘lov qabul qiladigan admin username’i va ish vaqti (hozir 08:00–23:00).
2. Operatorning Telegram ID raqami.
3. Ikkinchi bot (admin bot) va ikkala token: `.env` ga yoziladi.
4. Gemini kaliti: `.env` ga yoziladi. Kunlik AI chegarasi (hozir $5).
5. Premium theme’lar va narxi (hozir Tech, Tarixiy, Ijodiy; narxi oddiy bilan bir xil).

## Boshqaruv paneli

`/boshqaruv/`: Django admin ustiga o‘zimizning ko‘rinish (`backend/apps/panel`), o‘zbekcha, yorug‘ va qorong‘i, telefonda ham ochiladi.

- **Bugun**: tushum, buyurtma, AI xarajati, yangi mijoz, sozlanmagan yoki buzilgan narsalar, kutayotgan ishlar, oxirgi buyurtmalar.
- **Pul**: 7, 30 yoki 90 kun. Faqat haqiqiy kirgan pul sanaladi: balansdan to‘langan buyurtma qayta qo‘shilmaydi, qaytarilgan pul ayriladi. AI xarajati so‘mda ko‘rinishi uchun Sozlamalarda dollar kursi yoziladi.
- To‘lov va kurs ishi faqat admin botda tasdiqlanadi. Titul ma’lumoti (F.I.Sh., OTM) panelda ko‘rsatilmaydi.
- Django’da yo‘q tarjimalar: `apps/panel/locale/uz/LC_MESSAGES/django.po`, o‘zgarsa `python3 scripts/locale.py`.

## Dizaynlar

42 ta: 6 oila, har birida 7 tadan (19 oddiy, 23 premium). Umumiy rasm: `namuna/dizaynlar.png`. 01 raqamlilari alohida, 02–07 `backend/tools/build_collection.py` va naqshlar `backend/tools/art.py` bilan chizilgan. PowerPoint shablonlari ko‘chirilmagan: huquqi Microsoft’da.
Tekshirildi: 42 dizayn × 20 mavzu = 840 taqdimot PDF qilinib ko‘rildi, eng uzun matn 4 tilda sig‘adi (`python -m tools.fit_report`). Ilovadagi rasmlar: `python -m tools.previews`.

07 raqamlilari fotosuratli: suratlar CC0 yoki NASA (jamoat mulki), ro‘yxati va manbasi `backend/tools/photos/LICENSES.md` da.

## Haqiqiy AI (Gemini, 2026-12-25)

- Kalitlar `scripts/kalit.sh` bilan kiritiladi, `manage.py check_keys` tekshiradi (kalitni ko‘rsatmaydi).
- Bepul tarifda kuchli modellar (Helium, Hydrogen) band bo‘lib qoldi, `gemini-3.5-flash-lite` javob berdi. Har vazifaga bir nechta model yoziladi: birinchisi band bo‘lsa, keyingisi.
- O‘lchandi (Flash-Lite, 10 slayd): $0.007–0.008, 16–20 soniya. Kuchli model sifati va kurs ishi hali o‘lchanmagan.
- Qoidalar kodda: har slaydning turi oldindan qotirilgan, kamida 4 band yoki 4 qator, reja slaydlar ro‘yxatidan olinadi, manbasiz statistikaga “[manba kerak]”, aralash alifbo va apostrof tuzatiladi, faqat xato slayd qayta so‘raladi.
- Avtomatik sinovlar haqiqiy AI’ga hech qachon murojaat qilmaydi (`tests/conftest.py`). Haqiqiy sinov: `python -m tools.real_deck <dizayn> <fan> <mavzu>`.


## Server (2026-12-25)

https://slaydo.doycha.uz, AWS t3.small (2 GB, 20 GB disk, 3 GB swap), kod `~/yopdim` da, HTTPS’ni Caddy qiladi. `TEST_MODE=false`. Zaxira nusxa har kuni 03:30 da, hozircha faqat serverning o‘zida.
Kalitlarni ko‘chirish va botlarni ulash: `scripts/serverga-kalit.sh`. Holat: `docker compose ps`, jurnal: `docker compose logs`.
