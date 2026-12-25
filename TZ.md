# Slayd va kurs ishi Mini App: texnik topshiriq

Dec 24, 2026 · @Bekmurod

Telegram Mini App talabaga slaydni PPTX yoki PDF, kurs ishini DOCX yoki PDF qilib tayyorlab beradi. To’lov karta orqali admin chatida qabul qilinadi, admin tasdiqlagach buyurtma yoki obuna ishga tushadi.

## 1. Loyiha doirasi

Birinchi versiya ikki mahsulotni avtomatik tayyorlaydi: slayd va kurs ishi. BMI avtomatik yozilmaydi, u admin bilan kelishiladi.

| Mahsulot | Fayl | To’lov | Kim bajaradi |
|---|---|---|---|
| Slayd | PPTX yoki PDF | Sahifabay yoki obuna | Tizim |
| Kurs ishi | DOCX yoki PDF | Sahifabay yoki obuna | Tizim |
| BMI | Kelishuv bo’yicha | Kelishuv bo’yicha | Admin |

Rollar

- Foydalanuvchi: buyurtma beradi, rejani tasdiqlaydi, to’laydi, faylni oladi.
- Operator: to’lovni tekshiradi, tasdiqlaydi yoki rad etadi.
- Superadmin: narx, tarif, theme, operator va statistikani boshqaradi.

Canva obunasi birinchi versiyaga kirmaydi: norasmiy tarif bloklansa, mijoz pulini bizdan so’raydi.

## 2. Ekranlar va foydalanuvchi yo’li

Foydalanuvchi avval hamma ma’lumotni kiritadi va rejani tasdiqlaydi, to’lov faqat oxirida so’raladi.

1. Bot /start xabari Mini App’ni ochadi.
1. Foydalanuvchi mahsulotni tanlaydi: slayd, kurs ishi yoki BMI.
1. Forma to’ldiriladi: fan, mavzu, hajm, til, format, qo’shimcha ma’lumot.
1. Slayd uchun theme tanlanadi.
1. AI reja tuzadi, foydalanuvchi uni tahrirlab tasdiqlaydi.
1. Buyurtma narxi va raqami chiqadi. Obunasi va limiti bor foydalanuvchi to’lovni o’tkazib yuboradi.
1. “Adminga yozish” tugmasi tayyor xabar bilan admin chatini ochadi.
1. Admin tasdiqlagach fayl tayyorlanadi, bot uni chatga yuboradi.

| Ekran | Tarkibi |
|---|---|
| Bosh sahifa | Mahsulot kartalari, obuna holati, oxirgi buyurtmalar |
| Buyurtma formasi | Qadamma-qadam maydonlar, narx har o’zgarishda yangilanadi |
| Theme galereyasi | Fanga mos 3 ta tavsiya, oilalar bo’yicha filtr, katta preview |
| Reja | Band qo’shish, o’chirish, joyini almashtirish, qayta tuzish |
| To’lov | Buyurtma raqami, summa, “Adminga yozish” tugmasi, holat |
| Buyurtmalarim | Holat, yuklab olish, qayta buyurtma |
| Obuna | Tariflar, qolgan limit, tugash sanasi |
| Profil | F.I.Sh., OTM, fakultet, yo’nalish, kurs, guruh, ilova tili |

Profil bir marta to’ldiriladi va titul varag’iga avtomatik tushadi. To’ldirilmagan forma qoralama sifatida saqlanadi.

## 3. Slayd moduli

AI faqat matn va tuzilmani beradi, ko’rinishni tanlangan theme belgilaydi. Shu sabab bitta mavzu har xil themeda har xil chiqadi.

| Maydon | Majburiy | Qoida |
|---|---|---|
| Fan | Ha | 2–100 belgi |
| Mavzu | Ha | 5–250 belgi |
| Slaydlar soni | Ha | 5–30, titul ham hisobga kiradi |
| Til | Ha | O’zbek lotin, o’zbek kirill, rus, ingliz |
| Format | Ha | PPTX yoki PDF |
| Theme | Ha | Galereyadan bitta |
| Qo’shimcha ma’lumot | Yo’q | 1000 belgigacha |

Generatsiya tartibi

1. AI tasdiqlangan reja bo’yicha har slayd uchun JSON qaytaradi.
1. Server JSON’ni sxema bo’yicha tekshiradi. Xato bo’lsa, 2 martagacha qayta so’raydi.
1. Matn layout sig’imidan oshsa, server uni AI’ga qisqartiradi yoki ikki slaydga bo’ladi.
1. python-pptx matnni theme shabloniga joylaydi.
1. LibreOffice PDF va preview rasmlarni chiqaradi.
1. Avtomatik tekshiruv slaydlar soni, bo’sh joylar va matn toshib ketmaganini tasdiqlaydi.

```text
{
  "layout": "two_column",
  "title": "Fotosintez bosqichlari",
  "columns": [
    {"heading": "Yorug'lik bosqichi", "items": ["Tilakoidda kechadi", "ATF hosil bo'ladi"]},
    {"heading": "Qorong'ilik bosqichi", "items": ["Stromada kechadi", "Glyukoza sintezlanadi"]}
  ],
  "notes": "Ma'ruzachi uchun qisqa izoh"
}
```

PPTX tahrirlanadigan bo’lishi shart: matn matn bo’lib, jadval va grafik PowerPoint obyekti bo’lib chiqadi. Rasmlar faqat tijoriy foydalanishga ruxsat bergan manbadan olinadi.

## 4. Themelar

30 ta theme 6 ta o’z dizayn oilamizdan yig’iladi, har oilada 5 ta variant bo’ladi. Tayyor shablon saytlaridan olinmaydi: masalan, Slidesgo shablonlarini o’zgartirib ham tarqatishga ruxsat bermaydi.

| Oila | Uslub | Mos fanlar |
|---|---|---|
| Akademik | Serif sarlavha, ingichka chiziqlar, oq fon | Huquq, pedagogika, filologiya |
| Minimal | Yirik shrift, ko’p bo’sh joy, bitta urg’u rangi | Menejment, psixologiya |
| Tech | To’q fon, to’r chiziqlar, monospace detallar | IT, muhandislik, matematika |
| Tabiat | Organik shakllar, iliq va yashil ranglar | Biologiya, tibbiyot, ekologiya |
| Tarixiy | Qog’oz tusi, milliy naqsh motivlari | Tarix, adabiyot, san’at |
| Ijodiy | Yorqin bloklar, katta raqamlar | Marketing, dizayn, chet tili |

Oila ichidagi farq: rang palitrasi, shrift jufti, dekor va titul kompozitsiyasi. Faqat rangi almashgan variant alohida theme hisoblanmaydi.

Har bir oilada 12 ta layout bor: titul, reja, bo’lim sarlavhasi, matn, ikki ustun, rasm va matn, jadval, grafik, taqqoslash, vaqt chizig’i, iqtibos, xulosa.

Theme paketi

- template.pptx: nomlangan slide layout va placeholder’lar.
- theme.json: oila, ranglar, shriftlar, mos fanlar, premium belgisi, har layoutning matn sig’imi.
- preview/: galereya uchun 4 ta rasm.

Shriftlar o’zbek lotin (o‘, g‘) va kirill harflarini to’liq qo’llashi, litsenziyasi tijoriy foydalanishga ruxsat berishi kerak. PPTX foydalanuvchi kompyuterida ham buzilmasligi uchun PowerPoint’da mavjud zaxira shrift ko’rsatiladi.

Yangi theme kod o’zgartirmasdan, admin paneldan ZIP yuklash orqali qo’shiladi.

## 5. Kurs ishi moduli

Hamma kurs ishi bitta standart bo’yicha chiqadi. Formatlashni AI emas, DOCX shabloni va kod bajaradi.

So’raladigan ma’lumot: OTM, fakultet, kafedra (ixtiyoriy), yo’nalish, kurs, guruh, F.I.Sh., fan, mavzu, sahifa soni (25, 30, 35 yoki 40), til, ilmiy rahbar (F.I.Sh. yoki bo’sh chiziq), shahar, format, qo’shimcha talablar.

| Parametr | Standart |
|---|---|
| Qog’oz | A4, vertikal |
| Hoshiyalar | Chap 3,0 sm, o’ng 1,5 sm, yuqori va past 2,0 sm |
| Asosiy matn | Times New Roman 14 pt, 1,5 interval, ikki chetdan tekis |
| Xatboshi | 1,25 sm |
| Jadval va rasm taglavhasi | 12 pt, 1,15 interval |
| Snoska | 10 pt, 1,0 interval |
| Sahifa raqami | Pastki o’rtada, titulda ko’rinmaydi, 2-betdan boshlanadi |

Tuzilma: titul, mundarija, kirish, I bob (3 band), II bob (3 band), xulosa va takliflar, glossariy (ixtiyoriy), adabiyotlar, ilovalar (ixtiyoriy).

Kirish qismi: dolzarbligi, maqsadi, 4–5 ta vazifa, obyekti, predmeti, metodlari, nazariy va amaliy ahamiyati, tuzilishi. “Tadqiqotning maqsadi” emas, “kurs ishining maqsadi” deb yoziladi.

II bob: kamida 3 ta jadval va 3 ta rangli grafik yoki chizma, mazmuni sohaga moslanadi. Bir guruh talabalarida misol va jadvallar takrorlanmaydi.

Manbalar

- 15–25 ta adabiyot va 10–16 ta snoska bo’ladi.
- AI manba yoki statistikani o’zi to’qimaydi. Faqat qidiruv yoki ichki bazadan topilgan, havolasi saqlangan manba ishlatiladi.
- Topilmagan joyga “[manba kerak]” belgisi qo’yiladi va foydalanuvchiga ro’yxat ko’rsatiladi. Kerakli son yig’ilmasa, soxta manba bilan to’ldirilmaydi.

Generatsiya: har bo’lim navbatda alohida yoziladi, keyingi bo’lim oldingilarining qisqa mazmunini oladi. Yakuniy hajm PDF’da sanaladi, ruxsat etilgan farq ±2 bet.

Taqriz va topshiriq varaqasi faqat bo’sh blank sifatida beriladi. Rahbar nomidan fikr yoki imzo yozilmaydi.

Ilovada ish “qoralama va yordamchi material” deb ataladi, antiplagiat foizi va’da qilinmaydi.

## 6. To’lov va obuna

To’lov admin chatida bo’ladi: ilova buyurtmani saqlaydi va tayyor xabar bilan admin chatini ochadi. Karta raqami ilovada ko’rsatilmaydi, uni admin yuboradi.

Sahifabay buyurtma xabari

```text
Assalomu alaykum!
Menga 💎 Premium taqdimot kerak: 10 ta slayd (15 000 so'm).

🆔 Buyurtma: SL-1042
📚 Fan: Biologiya
📝 Mavzu: Fotosintez
🌐 Til: O'zbek (lotin)
🎨 Theme: Tabiat 03
📄 Format: PPTX
ℹ️ Qo'shimcha ma'lumot: 3 ta jadval bo'lsin
```

Obuna xabari

```text
Assalomu alaykum!
Menga ⭐ Oylik obuna kerak ([narx] so'm).

🆔 So'rov: OB-218
```

Jarayon

1. Server buyurtmani va narxni saqlaydi, raqam beradi.
1. Ilova https://t.me/<admin>?text=<xabar> havolasini Telegram ichida ochadi.
1. Foydalanuvchi xabarni o’zi yuboradi, kartaga to’laydi va chekni shu chatga tashlaydi.
1. Operator pul tushganini bankda tekshiradi, chek rasmining o’zi yetarli emas.
1. Operator admin botda buyurtma raqami bo’yicha “Tasdiqlash” yoki “Rad etish”ni bosadi.
1. Tasdiqlansa, generatsiya boshlanadi yoki obuna yoqiladi. Foydalanuvchiga xabar boradi.

Xabarni foydalanuvchi o’zgartirib yuborishi mumkin. Shuning uchun operator summa va tarkibni faqat admin botdagi buyurtmadan ko’radi.

Obuna qoidalari

- Muddat tasdiqlangan paytdan 30 kun, avtomatik yechib olish yo’q.
- Har tarifda slayd va kurs ishi uchun alohida sahifa limiti bor, cheksiz tarif yo’q.
- Limit generatsiya boshida band qilinadi, xato bo’lsa qaytariladi.
- Uzaytirilsa, yangi 30 kun eski muddat oxiriga qo’shiladi.
- Tugashiga 3 kun va 1 kun qolganda bot eslatadi.

Asosiy xavf: bot bloklanishi

Admin chatiga o’tkazish Telegram qoidasidan ozod qilmaydi. Hujjatga ko’ra, raqamli tovar va xizmat sotadigan bot barcha to’lovni Telegram Stars’da olishi kerak. 2026-yil noyabrda Telegram ishlab chiquvchilarni bu haqda ogohlantirgan.

Shu sabab to’lov moduli almashtiriladigan qilib yoziladi: manual_admin va telegram_stars provayderlari bitta interfeysda ishlaydi. Stars’ga o’tish admin paneldagi sozlama bilan bajariladi. Foydalanuvchi va buyurtmalar bazasi botga bog’lanib qolmasligi uchun har kuni zaxiralanadi.

## 7. Buyurtma holatlari

Holat faqat serverda va faqat quyidagi o’tishlar bo’yicha o’zgaradi. Har o’zgarish kim va qachon qilgani bilan jurnalga yoziladi.

| Holat | Ma’nosi | Keyingi holat |
|---|---|---|
| draft | Forma to’ldirilmoqda | outline_ready |
| outline_ready | Reja tuzildi, tasdiq kutilmoqda | awaiting_payment, queued (obuna bilan) |
| awaiting_payment | Admin chatiga o’tkazildi | queued, rejected, expired |
| queued | Navbatda | generating |
| generating | Tayyorlanmoqda | done, failed |
| done | Fayl yuborildi | queued (qayta ishlash) |
| failed | 3 urinishdan keyin ham xato | queued, refunded |
| rejected | Operator rad etdi, sababi yozilgan | awaiting_payment |
| expired | 48 soat ichida tasdiqlanmadi | awaiting_payment |
| refunded | Pul yoki limit qaytarildi | Yakuniy |

“Tasdiqlash” ikki marta bosilsa ham buyurtma bir marta ishga tushadi.

## 8. Admin bot va panel

Operator kundalik ishni Telegram’da bajaradi, sozlamalar esa web panelda turadi.

Admin bot

- Yangi buyurtma kartasi: raqam, foydalanuvchi, mahsulot, hajm, summa.
- “Tasdiqlash”, “Rad etish” (sababi bilan) va “Mijozga yozish” tugmalari.
- Raqam bo’yicha qidiruv: SL-1042.
- 15 daqiqadan ortiq kutgan to’lovlar haqida eslatma.
- BMI so’rovlari alohida belgi bilan keladi.

Web panel

- Narxlar: mahsulot, hajm va theme turi bo’yicha.
- Tariflar: narx, muddat, sahifa limitlari.
- Themelar: yuklash, yoqish, o’chirish, tartiblash.
- Foydalanuvchilar: obuna berish, limit qo’shish, bloklash.
- Statistika: tushum, buyurtmalar, reja–to’lov konversiyasi, bitta fayl uchun AI xarajati.
- Xatolar: muvaffaqiyatsiz generatsiyalar va qayta ishga tushirish.
- Ommaviy xabar: faqat rozilik bergan foydalanuvchilarga.

## 9. Texnik arxitektura

Backend Django REST Framework’da, uzoq ishlar Celery navbatida bajariladi. API so’rovi generatsiya tugashini kutmaydi.

| Qism | Texnologiya |
|---|---|
| Mini App | React, TypeScript, Vite, Telegram WebApp SDK |
| Backend | Django, DRF, PostgreSQL |
| Navbat | Celery, Redis (slides, coursework, convert navbatlari) |
| Botlar | aiogram (mijoz bot va admin bot) |
| Hujjat | python-pptx, python-docx va DOCX shablon, LibreOffice headless |
| Fayllar | S3 mos ombor, muddatli havola |
| AI | Provayderdan mustaqil adapter, reja va matn uchun alohida model |
| Kuzatuv | Sentry, navbat uzunligi va AI xarajati metrikalari |

Asosiy modellar

| Model | Muhim maydonlar |
|---|---|
| User | telegram_id, language, is_blocked |
| StudentProfile | user, full_name, university, faculty, direction, course, group |
| Theme | family, code, template_file, config, is_premium, is_active |
| Order | number, user, product, params (JSON), theme, price, status |
| Outline | order, content (JSON), version, approved_at |
| Payment | order yoki subscription, provider, amount, status, confirmed_by |
| Plan | name, price, days, slide_limit, coursework_limit |
| Subscription | user, plan, starts_at, ends_at, status |
| UsageLedger | subscription, order, pages, type (reserve, commit, release) |
| GeneratedFile | order, format, storage_key, expires_at |
| Source | order, title, authors, year, url, verified |
| StatusLog | order, from_status, to_status, actor, created_at |

API

| Metod va yo’l | Vazifa |
|---|---|
| POST /api/auth/telegram/ | initData tekshiruvi, token |
| GET, PATCH /api/profile/ | Profil |
| GET /api/themes/?subject= | Galereya va tavsiyalar |
| POST /api/price/ | Narx hisoblash |
| GET, POST /api/orders/ | Ro’yxat va yangi buyurtma |
| GET, PATCH, DELETE /api/orders/{id}/ | Bitta buyurtma, o’chirish faqat draftda |
| POST /api/orders/{id}/outline/ | Rejani tuzish yoki qayta tuzish |
| PATCH /api/orders/{id}/outline/ | Rejani tahrirlash |
| POST /api/orders/{id}/checkout/ | Rejani tasdiqlash, admin havolasi yoki obunadan yechish |
| GET /api/orders/{id}/file/ | Muddatli yuklab olish havolasi |
| GET /api/plans/ | Tariflar |
| GET, POST /api/subscriptions/ | Obuna holati va so’rovi |

View’lar birlashtirilgan generic class’larda yoziladi (ListCreateAPIView, RetrieveUpdateDestroyAPIView), ruxsatlar get_permissions() orqali beriladi.

## 10. Dizayn talablari

Ko’rinish iOS 27 Liquid Glass uslubida bo’ladi. Mini App web sahifa bo’lgani uchun effekt CSS bilan yaqinlashtiriladi, tizimning asl komponenti ishlatilmaydi.

- Shisha qatlam: faqat pastki navigatsiya, suzuvchi tugma, sheet va yuqori panelda.
- Kontent: forma, matn va theme preview’lari tiniq, shaffof bo’lmagan yuzada.
- Zaxira variant: backdrop-filter ishlamasa yoki qurilma sekin bo’lsa, yaxlit fon chiqadi.
- Mavzu: yorug’ va qorong’i rejim Telegram sozlamasidan olinadi.
- O’qilishi: matn kontrasti kamida 4,5:1, bosiladigan maydon kamida 44×44 px.
- Harakat: foydalanuvchi animatsiyani kamaytirgan bo’lsa, o’tishlar o’chadi.
- Telegram: native “Orqaga” tugmasi, haptic javob va xavfsiz chegaralar qo’llanadi.
- Holatlar: har ekranning yuklanish, bo’sh va xato ko’rinishi chiziladi.

Ilova tili: o’zbek lotin, o’zbek kirill va rus.

## 11. Xavfsizlik va sifat

Quyidagi raqamlar boshlang’ich maqsad, yuklama sinovidan keyin aniqlashtiriladi.

| Ko’rsatkich | Talab |
|---|---|
| API javobi | 95% so’rov 500 ms ichida, AI so’rovlaridan tashqari |
| Reja | 30 soniyagacha |
| 10 ta slayd | Navbatdan keyin 3 daqiqagacha |
| 30 betlik kurs ishi | Navbatdan keyin 20 daqiqagacha |
| Bepul reja | Bir foydalanuvchiga kuniga 5 ta |
| Fayl saqlanishi | 30 kun |
| Zaxira nusxa | Har kuni, tiklash oyda bir marta sinaladi |

- initData imzosi serverda tekshiriladi, muddati o’tgani qabul qilinmaydi.
- Narx faqat serverda hisoblanadi, ilovadan kelgan summa ishlatilmaydi.
- Foydalanuvchi faqat o’z buyurtma va fayllarini ko’radi.
- Tasdiqlash huquqi faqat ro’yxatdagi operatorlarda, har amal jurnalga tushadi.
- Karta raqami va chek rasmlari bazada saqlanmaydi.
- Foydalanuvchi matni AI uchun ma’lumot sifatida ajratiladi, tizim ko’rsatmasini o’zgartira olmaydi.
- Foydalanuvchi profilini va fayllarini o’chira oladi.
- Bir kunlik AI xarajati chegaradan oshsa, admin ogohlantiriladi.

## 12. Bosqichlar va qabul mezonlari

Slayd birinchi chiqadi, kurs ishi to’lov jarayoni haqiqiy mijozlarda sinalgandan keyin qo’shiladi.

| Bosqich | Tarkibi | Qachon tugagan hisoblanadi |
|---|---|---|
| 1. Hujjat yadrosi | JSON sxema, 6 ta theme (har oiladan bittadan), PPTX va PDF | 20 ta turli mavzu 6 ta themeda matn toshmasdan chiqadi |
| 2. MVP | Mini App, reja, admin chati orqali to’lov, admin bot | Buyurtma boshidan faylgacha kodga tegmasdan o’tadi |
| 3. Obuna | Tariflar, limitlar, eslatmalar | Limit parallel buyurtmalarda ham oshib ketmaydi |
| 4. Kurs ishi | DOCX shablon, bo’limlab yozish, manba qidiruvi | 10 ta sinov ishi standart jadvaliga to’liq mos, manbalar ochiladi |
| 5. O’sish | Qolgan 24 ta theme, referal, bitta slaydni qayta yozish, himoya savollari | Har theme 1-bosqich sinovidan o’tadi |

Har bosqichda tekshiriladi

- PPTX PowerPoint, Google Slides va telefonda xatosiz ochiladi.
- O’zbek lotin va kirill harflari hech bir themeda buzilmaydi.
- Generatsiya xatosida foydalanuvchi puli yoki limitini yo’qotmaydi.
- Mini App iOS, Android va Telegram Desktop’da ishlaydi.

## 13. Hal qilinadigan savollar

Bular 2-bosqich boshlanishidan oldin aniqlanishi kerak.

- ☐ Loyiha va bot nomi
- ☐ To’lov qabul qiladigan admin username’i va ish vaqti
- ☐ Oddiy va premium slayd narxi (15 000 so’m hozircha misol)
- ☐ Kurs ishining 25, 30, 35 va 40 bet uchun narxi
- ☐ Oylik tariflar soni, narxi va sahifa limitlari
- ☐ Pul qaytarish qoidasi: qaysi holatda va necha kunda
- ☐ AI provayder: bitta slayd va kurs ishi tannarxi sinovda o’lchanadi
- ☐ Telegram ogohlantirish yuborsa, Stars’ga kim va qachon o’tkazadi
