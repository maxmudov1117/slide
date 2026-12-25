# Texnik topshiriq (TZ): talabalar uchun AI slayd Mini App

**Versiya:** 1.2 · **Sana:** 2026-12-22 · **Egasi:** Bekmurod
**Nomi:** Yopdim (egasi 2026-12-22 da tanladi)

**Belgilar**
- `[QAROR]`: egasi tasdiqlashi kerak. Yonida men tanlagan boshlang'ich variant yozilgan.
- `[TAXMIN]`: tekshirilmagan raqam, sinovdan keyin o'zgaradi.

---

## 1. Qisqacha

Talaba Telegram'da botni ochadi, START bosadi, mavzuni yozadi va bir necha daqiqada tayyor taqdimot oladi. **Birinchi taqdimot bepul, keyingilari pullik.** Ilova iOS uslubida ishlaydi. To'lov kartaga qilinadi, chekni admin Telegram bot orqali tasdiqlaydi.

### 1.1. Muammo
Talabalar taqdimotga ko'p vaqt sarflaydi: reja tuzish, o'zbekcha matn yozish, dizayn va OTM talabiga moslash qiyin.

### 1.2. Yechim va farqimiz
1. Toza, imlo xatosiz o'zbekcha matn
2. Professional shablonlar
3. O'zbekiston OTMlariga mos titul: OTM, fakultet, guruh, o'qituvchi
4. O'ylab topilmagan, tekshirilgan manbalar
5. PowerPoint'da tahrirlanadigan haqiqiy PPTX
6. **Asosiy farq, himoyaga tayyorlash:** talaba o'z ishini (DOCX/PDF) yuklaydi va undan taqdimot, nutq matni hamda ehtimoliy savollarni oladi

### 1.3. Auditoriya
- Asosiy: OTM talabalari, 17–25 yosh, asosan telefon ishlatadi
- Ikkinchi: kollej, litsey va yuqori sinf o'quvchilari

### 1.4. MVP maqsadlari
| Ko'rsatkich | Maqsad `[TAXMIN]` |
|---|---|
| START bosganlardan birinchi taqdimotni olganlar | ≥ 50% |
| Bepul taqdimot olganlardan to'laganlar | ≥ 5% |
| Muvaffaqiyatli yaratish | ≥ 97% |
| 10 slaydli taqdimot tayyor bo'lish vaqti | ≤ 2 daqiqa |
| Chekni tasdiqlash vaqti (ish vaqtida, mediana) | ≤ 15 daqiqa |

---

## 2. Qamrov

### 2.1. MVP ga kiradi
- Telegram bot va Mini App
- Avtomatik kirish va talaba profili
- Taqdimot yaratish: mavzu → reja → dizayn → tayyor fayl
- PPTX va PDF
- **Himoya to'plami:** o'z faylidan taqdimot + nutq matni + 10 ta ehtimoliy savol va javob
- Birinchi bepul taqdimot, pullik paketlar
- Karta orqali to'lov va chekni botda tasdiqlash
- Referal tizimi
- Admin boshqaruvi va statistika
- O'zbek (lotin) va rus interfeysi. Taqdimot tili: o'zbek, rus, ingliz

### 2.2. MVP ga kirmaydi
| Funksiya | Bosqich |
|---|---|
| Mustaqil ish va referat (DOCX) | 2 |
| Kurs ishi, bobma-bob | 3 |
| Click/Payme avtomatik to'lovi | Kuniga 20–30 chekdan oshganda |
| App Store / Google Play ilovasi | Talab isbotlangandan keyin |

---

## 3. Rollar

| Rol | Huquqlari |
|---|---|
| Talaba | O'z profili, ishlari va buyurtmalari |
| Moderator | Cheklarni ko'rish, tasdiqlash, rad etish |
| Admin | Hammasi: narx, foydalanuvchi, statistika, xabar yuborish |

Rollar Telegram ID bo'yicha bazada saqlanadi. Birinchi admin ID `.env` orqali beriladi.

---

## 4. Foydalanuvchi yo'li

```text
Reklama / do'st havolasi
        ↓
Bot → START → salomlashuv + "Ilovani ochish"
        ↓
Mini App → avtomatik kirish → 3 ekranli tanishtiruv
        ↓
Mavzu → sozlamalar → reja → dizayn
        ↓
Profil ma'lumoti (titul uchun, o'tkazib yuborsa bo'ladi)
        ↓
BIRINCHI TAQDIMOT BEPUL → ko'rish → PPTX / PDF
        ↓
Ikkinchi taqdimot → paket tanlash
        ↓
Karta + aniq summa → chek yuklash → admin ✅
        ↓
Kredit qo'shiladi → bot xabar beradi → yaratish davom etadi
```

**Muhim qoida:** profil to'ldirish START dan keyin majburiy emas. Avval foyda ko'rsatiladi, titul ma'lumoti kerak bo'lganda so'raladi. Uzun anketa foydalanuvchini yo'qotadi.

---

## 5. Telegram bot

### 5.1. Buyruqlar
| Buyruq | Vazifasi |
|---|---|
| `/start` | Salomlashuv va "Ilovani ochish" tugmasi |
| `/start ref_<kod>` | Referal bilan kirish |
| `/start src_<manba>` | Reklama manbasini yozish |
| `/help` | Savol-javob |
| `/paysupport` | To'lov bo'yicha yordam |
| `/admin` | Faqat admin va moderatorga |

### 5.2. Salomlashuv matni
> Salom, {ism}! 👋
> Mavzuni yozing, professional taqdimotni bir necha daqiqada tayyorlaymiz.
> 🎁 Birinchi taqdimot bepul.
>
> **[Ilovani ochish]**

### 5.3. Bot xabarlari
| Hodisa | Xabar |
|---|---|
| Taqdimot tayyor | "Taqdimotingiz tayyor" + ochish tugmasi va fayl |
| Yaratish xatosi | "Xatolik bo'ldi, kreditingiz qaytarildi" |
| Chek qabul qilindi | "Chek tekshirilmoqda, odatda 15 daqiqa" |
| To'lov tasdiqlandi | "+{n} ta taqdimot qo'shildi" |
| Rad etildi | Sabab + "Qayta yuborish" |
| Boshlab tugatmagan | 24 soatdan keyin bitta eslatma |

Reklama xabari haftasiga ko'pi bilan 1 ta, uni o'chirish tugmasi bilan.

---

## 6. Mini App ekranlari

Pastda 3 ta tab: **Yaratish · Ishlarim · Profil**.

### E1. Tanishtiruv (faqat birinchi marta)
- 3 ta ekran: "Mavzuni yozing", "Dizaynni tanlang", "Tayyor faylni oling"
- "O'tkazib yuborish" doim ko'rinadi
- Oxirida shartlar va maxfiylik siyosatiga rozilik

### E2. Yaratish (bosh ekran)
- Katta sarlavha: "Nima tayyorlaymiz?"
- Mavzu maydoni, 5–200 belgi
- Holat yorlig'i: "1 ta bepul" yoki "Qoldi: 4 ta"
- Mashhur mavzular va oxirgi 3 ta ish

### E3. Sozlamalar (bottom sheet)
| Maydon | Qiymat | Boshlang'ich |
|---|---|---|
| Til | O'zbek / Rus / Ingliz | O'zbek |
| Slaydlar soni | 8 / 10 / 15 / 20 | 10 |
| Uslub | Akademik / Sodda / Ijodiy | Akademik |
| Qo'shimcha talab | 500 belgigacha | Bo'sh |

Bepul taqdimotda ko'pi bilan 10 slayd. 15 va 20 yonida qulf belgisi turadi.

### E4. Reja
- AI tuzgan slaydlar ro'yxati
- Nomini o'zgartirish, qo'shish, o'chirish, surib joyini almashtirish
- "Qayta tuzish": bitta ish uchun 3 marta
- **Reja tuzish kredit yechmaydi.** Kuniga 10 ta reja limiti bor

### E5. Dizayn
- MVP da 8 ta shablon: 5 ta oddiy, 3 ta premium
- Har birida haqiqiy ko'rinish rasmi
- Premium shablonlar pullik taqdimotlarda ochiq

### E6. Titul ma'lumoti
- OTM, fakultet, guruh, F.I.Sh., o'qituvchi, shahar
- Profilda bo'lsa avtomatik to'ladi, "O'tkazib yuborish" bor

### E7. Yaratilmoqda
- Haqiqiy bosqichlar: "Matn yozilmoqda", "Dizayn qo'yilmoqda", "Fayl tayyorlanmoqda"
- "Yopishingiz mumkin, tayyor bo'lsa bot xabar beradi"

### E8. Natija
- Slaydlarni surib ko'rish
- PPTX va PDF olish, botga yuborish
- Bitta slayd matnini tahrirlash
- Bitta slaydni qayta yaratish: har ishda 3 marta bepul
- Eslatma: "AI xato qilishi mumkin. Topshirishdan oldin tekshiring"
- Baholash: 👍 / 👎 va izoh

### E9. Ishlarim
- Ro'yxat, holatlar: qoralama, yaratilmoqda, tayyor, xato
- Qidirish, nusxalash, o'chirish
- Bo'sh holat: "Birinchi taqdimotingizni yarating"

### E10. Profil
- Telegram rasmi va ismi
- Qolgan taqdimotlar soni va "To'ldirish" tugmasi
- Titul ma'lumotlari
- To'lovlar tarixi
- Do'st taklif qilish
- Til, mavzu (yorug' / tungi / avtomatik)
- Yordam, shartlar, ma'lumotlarimni o'chirish

### E11. Paketlar
- 3 ta paket, o'rtadagisi "Eng foydali"
- Har taqdimot narxi ko'rsatiladi
- Soxta chegirma va soxta taymer ishlatilmaydi

### E12. To'lov (9-bo'lim)

### 6.1. Har ekran uchun majburiy holatlar
Yuklanish (skeleton), bo'sh, xato va qayta urinish, internet yo'q, sessiya tugagan.

---

## 7. Dizayn: iOS uslubi

### 7.1. Asoslar
| Element | Qoida |
|---|---|
| Shrift | iOS da tizim shrifti (San Francisco), Android'da Inter |
| Matn | Katta sarlavha 34, sarlavha 22, asosiy 17, izoh 13 |
| Oraliq | 4 px ga karrali, yon chekka 16 px |
| Burchak | Kartochka 16, tugma 14, bottom sheet 24 px |
| Tugma | Balandligi 50 px, har ekranda bitta asosiy tugma |
| Bosish maydoni | Kamida 44×44 px |

### 7.2. Ranglar
| Token | Yorug' | Tungi |
|---|---|---|
| Fon | `#F2F2F7` | `#000000` |
| Kartochka | `#FFFFFF` | `#1C1C1E` |
| Matn | `#000000` | `#FFFFFF` |
| Ikkinchi matn | `#6C6C70` | `#AEAEB2` |
| Asosiy rang `[QAROR]` | `#0066D6` | `#409CFF` |
| Muvaffaqiyat | `#1F7A35` | `#30D158` |
| Xato | `#C5221F` | `#FF6961` |

Tugma yozuvi: yorug' rejimda oq, tungi rejimda qora (`#000000`). Tungi rejimdagi och ko'k ustida oq yozuv yaxshi o'qilmaydi.

### 7.3. Harakat
- Ekran o'tishi 250–350 ms, bottom sheet pastdan chiqadi va surib yopiladi
- Muhim amallarda Telegram haptic
- "Reduce Motion" yoqilgan bo'lsa animatsiya kamayadi

### 7.4. Telegram bilan moslik
- Telegram `BackButton`, xavfsiz chekkalar (safe area) va mavzu o'zgarishi qo'llanadi
- Klaviatura asosiy tugmani yopib qo'ymaydi
- 360 px kenglikdan boshlab ishlaydi
- iOS, Android va Telegram Desktop'da tekshiriladi

**Logotip:** Y harfi (B variant, egasi 2026-12-22 da tanladi), fayllar `brand/final/` da. Rangi `#0066D6`, belgi oq.

Apple logotipi va ikonkalari ishlatilmaydi. Ikonkalar ochiq litsenziyali to'plamdan olinadi.

---

## 8. Taqdimot yaratish

### 8.1. Jarayon
1. Mavzu tekshiriladi: uzunlik, taqiqlangan mazmun
2. AI reja tuzadi, talaba tasdiqlaydi
3. 1 ta kredit band qilinadi
4. AI har slayd uchun qat'iy JSON qaytaradi
5. JSON sxema bo'yicha tekshiriladi, xato bo'lsa ko'pi bilan 2 marta qayta so'raladi
6. Matn shablonga joylanadi, sig'masligi tekshiriladi
7. PPTX, PDF va ko'rish rasmlari tayyorlanadi
8. Kredit yechiladi va bot xabar beradi. **Xato bo'lsa kredit qaytadi**

### 8.2. Slayd turlari
Titul, reja, matn, ikki ustun, taqqoslash, jadval, diagramma, bosqichlar, iqtibos, xulosa, adabiyotlar.

### 8.3. Matn sifati
- Bir slaydda ko'pi bilan 6 band, har bandda taxminan 15 so'z
- `oʻ`, `gʻ` va tutuq belgisi butun matnda bir xil yoziladi
- Shablon shriftlari o'zbek lotin va kirill harflarini qo'llaydi
- Statistika manbasiz yozilmaydi

### 8.4. Manbalar
- AI o'zi "eslagan" adabiyot chiqarilmaydi
- Manba ochiq ilmiy katalogdan (masalan Crossref, OpenAlex) topiladi va mavjudligi tekshiriladi
- Topilmasa: "Tekshirilgan manba topilmadi, o'zingiz qo'shing"

### 8.5. AI provayder
- Alohida modul, provayderni almashtirsa bo'ladi
- `[QAROR]` Model o'zbekcha 30 ta mavzuda sinab tanlanadi. Mezonlar: til sifati, narx, tezlik
- Bepul taqdimot arzon modelda, pulligi kuchliroq modelda yaratiladi. Bepul taqdimotning to'liq tannarxi 300 so'mdan oshmasin `[TAXMIN]`
- Har ishning token xarajati yoziladi
- Kunlik umumiy xarajat limiti bor, 80% da adminga ogohlantirish
- Talaba matni AI uchun ma'lumot, tizim ko'rsatmasi emas

### 8.6. Akademik halollik
Ilova **yordamchi** sifatida taqdim etiladi. "Sizning o'rningizga topshiramiz", "AI ekanini hech kim bilmaydi" kabi va'dalar ilovada ham, reklamada ham yo'q.

---

## 9. Narx va to'lov

### 9.1. Paketlar `[QAROR]` `[TAXMIN]`
| Paket | Narx | Tarkibi |
|---|---|---|
| Bepul | 0 | Birinchi taqdimot, 10 slaydgacha |
| 1 ta | 5 000 so'm | 1 ta taqdimot |
| 5 ta | 19 000 so'm | 5 ta taqdimot, bittasi 3 800 so'm |
| **Himoya to'plami** (asosiy taklif) | 15 000 so'm | O'z faylidan taqdimot + nutq + 10 ta savol-javob |

Bozor narxi (2026-12-22 da ko'rilgan): slide.uz da 10 slayd 5 000 so'm, 18 ta ish 36 000, 70 ta ish 70 000 so'm (30 kun). Faqat narx bilan yutib bo'lmaydi.

- 1 kredit = 1 taqdimot, 20 slaydgacha. Himoya to'plami alohida hisoblanadi
- Sotib olingan kredit muddati cheklanmaydi
- Bepul taqdimotning oxirgi slaydida kichik Yopdim belgisi, pullikda yo'q
- Narxlar admin orqali o'zgaradi, eski buyurtma narxi o'zgarmaydi

### 9.1.1. Foyda hisobi `[TAXMIN]`
Asos: pullik taqdimot tannarxi 1 900 so'm, himoya to'plami 4 000, bepul taqdimot 300, soliq 1%, doimiy xarajat oyiga 500 000 so'm. Xaridlar: 40% bitta, 30% beshta, 30% himoya. Egasining ish vaqti va reklama kirmagan.

| Holat | 1 to'lovchidan qoladi | Xarajatni qoplash | Oyiga 5 mln so'm foyda |
|---|---|---|---|
| 5% to'laydi | 1 268 so'm | 395 to'lovchi | 4 338 to'lovchi (86 760 yangi foydalanuvchi) |
| 10% to'laydi | 4 268 so'm | 118 to'lovchi | 1 289 to'lovchi (12 890 yangi foydalanuvchi) |
| 10% to'laydi va 2 marta oladi | 11 536 so'm | 44 to'lovchi | 477 to'lovchi (4 770 yangi foydalanuvchi) |

### 9.2. Karta orqali to'lov
1. Talaba paketni tanlaydi, buyurtma yaratiladi
2. Ekranda: karta raqami, egasining ismi, **aniq summa**, ikkalasi uchun nusxalash tugmasi
3. Summa takrorlanmas: narxga 1–199 so'm qo'shiladi (19 000 → 19 047). Ochiq buyurtmalar orasida bir xil summa bo'lmaydi
4. Talaba o'tkazma qiladi va chekni yuklaydi (JPG, PNG, WebP, PDF, 10 MB gacha)
5. Chek botdan admin yoki moderatorga keladi
6. Moderator **bank ilovasida pul tushganini tekshiradi** va tugmani bosadi
7. Kredit qo'shiladi, talabaga xabar ketadi

### 9.3. Adminga keladigan xabar
```text
💳 Yangi to'lov  #A1024
Talaba:  Ism (@username, ID)
Paket:   5 ta taqdimot
Summa:   19 047 so'm
Vaqt:    22.12.2026 14:32
Oldingi to'lovlari: 2 ta

[✅ Tasdiqlash]   [❌ Rad etish]
```
Rad etish sabablari: pul tushmagan · summa noto'g'ri · chek o'qilmaydi · boshqa.

### 9.4. Buyurtma holatlari
```text
yaratildi → chek yuborildi → tasdiqlandi
    ↓              ↓
muddati tugadi   rad etildi → chek qayta yuborildi
```
- Chek yuklash muddati 24 soat. Shu vaqt ichida summa boshqaga berilmaydi

### 9.5. Himoya qoidalari
- Ikki marta bosish yoki ikki moderator bir vaqtda bosishi kreditni ikki marta qo'shmaydi (bazada qulf va takrorlanmas yozuv)
- Boshqa buyurtmada ishlatilgan chek fayli belgilab ko'rsatiladi. Rad etilgan buyurtmaga o'sha chekni qayta yuborsa bo'ladi
- Tugmani bosgan odamning Telegram ID si har safar tekshiriladi
- Har tasdiq kim va qachon qilgani bilan yoziladi
- Kredit tarixi o'chirilmaydi, tuzatish yangi yozuv bilan qilinadi
- Karta raqami faqat server sozlamasida. CVV, PIN va SMS kod hech qachon so'ralmaydi
- Telegram'ga yuborilmagan chek qayta yuboriladi va admin panelda ham ko'rinadi

### 9.6. Telegram qoidasi: `[QAROR]`
Telegram qoidasiga ko'ra Mini App ichida raqamli mahsulot [Telegram Stars orqali sotilishi kerak](https://telegram.org/tos/bot-developers). Karta to'lovi ilova ichida bo'lsa, ogohlantirish yoki cheklov xavfi bor.

**Boshlang'ich variant:** karta to'lovi alohida veb-saytda (Telegram orqali kirish bilan), Mini App ichida esa Stars. Mini App'dan saytga yo'naltirish ham qoidaga zid deb topilishi mumkin, shuning uchun xavf to'liq yo'qolmaydi. To'lov moduli ikkala usulni qo'llaydi va har biri sozlamadan yoqiladi yoki o'chiriladi.

### 9.7. Pul qaytarish
Texnik xatoda kredit avtomatik qaytadi. Pul qaytarish so'rovi `/paysupport` orqali, admin 3 ish kunida ko'rib chiqadi.

### 9.8. Soliq
Sotuvdan oldin o'zini o'zi band qilgan shaxs yoki YaTT sifatida ro'yxatdan o'tish va kartaga to'lov olish tartibi soliq maslahatchisi bilan aniqlanadi.

---

## 10. Referal

- Har talabaning shaxsiy havolasi bor
- Do'sti kirib, birinchi taqdimotini yaratsa, taklif qilgan 1 ta kredit oladi
- Oyiga ko'pi bilan 5 ta bonus `[TAXMIN]`
- O'zini taklif qilish va botdan oldin foydalangan akkaunt hisoblanmaydi
- Natija ulashilganda tayyor matn va havola chiqadi

---

## 11. Admin

**Botda (telefon uchun):** cheklar, bugungi tushum, kutayotgan cheklar soni.

**Veb panelda:**
| Bo'lim | Imkoniyat |
|---|---|
| Bosh sahifa | Yangi foydalanuvchi, taqdimot, tushum, AI xarajati, foyda |
| To'lovlar | Filtr, tasdiqlash, rad etish, CSV |
| Foydalanuvchilar | Qidirish, kredit qo'shish (sabab bilan), bloklash |
| Paketlar | Narx, tarkib, yoqish/o'chirish |
| Shablonlar | Qo'shish, tartib, premium belgisi |
| Marketing | Manba havolalari, natijalari, promo-kod |
| Xabar yuborish | Segment, sinov xabari, vaqtni belgilash |
| Tizim | Xatolar, navbat, AI limiti, yaratishni to'xtatish |

---

## 12. Texnik arxitektura

```text
Telegram ─→ Bot (aiogram) ─┐
Mini App (React) ──────────┼─→ API (FastAPI) ─→ PostgreSQL
To'lov sayti / Admin ──────┘        │
                                    ├─→ Redis navbati ─→ Worker ─→ AI provayder
                                    └─→ Fayl ombori (S3) ←─┘ PPTX / PDF
```

| Qism | Tanlov | Sabab |
|---|---|---|
| Mini App | React, TypeScript, Vite | Tez yuklanadi |
| API | Python, FastAPI | Fayl va AI kutubxonalari bilan bir tilda |
| Bot | aiogram, webhook | Python, barqaror |
| Baza | PostgreSQL | To'lov uchun ishonchli tranzaksiya |
| Navbat | Redis va worker | Yaratish API'ni to'xtatib qo'ymaydi |
| PPTX | python-pptx | Tahrirlanadigan fayl |
| PDF | LibreOffice (headless) | PPTX dan bir xil ko'rinish |
| Joylash | Docker Compose, bitta VPS | MVP uchun arzon va yetarli |

### 12.1. Asosiy jadvallar
| Jadval | Muhim maydonlar |
|---|---|
| `users` | telegram_id (takrorlanmas), ism, til, rol, manba, taklif_qilgan, bloklangan |
| `profiles` | user_id, OTM, fakultet, guruh, F.I.Sh. |
| `projects` | user_id, mavzu, til, sozlamalar, reja, holat, shablon |
| `slides` | project_id, tartib, tur, mazmun (JSON) |
| `files` | project_id, tur, kalit, hajm, o'chirish_sanasi |
| `packages` | nom, narx, kredit, faol |
| `orders` | user_id, paket, narx, aniq_summa, usul, holat, muddat |
| `receipts` | order_id, fayl, hash, holat, sabab, tekshirgan, vaqt |
| `credit_ledger` | user_id, miqdor, sabab, manba_id (takrorlanmas) |
| `referrals` | taklif_qilgan, kelgan (takrorlanmas), holat |
| `ai_usage` | project_id, model, token, xarajat |
| `events` | user_id, hodisa, ma'lumot, vaqt |
| `audit_log` | kim, amal, obyekt, vaqt |

Pul butun sonda saqlanadi. Kredit qoldig'i `credit_ledger` yig'indisiga teng bo'lishi shart.

### 12.2. Asosiy API
| Metod | Yo'l | Vazifa |
|---|---|---|
| POST | `/auth/telegram` | `initData` ni tekshirib kirish |
| GET / PATCH / DELETE | `/me` | Profil, ma'lumotni o'chirish |
| POST | `/projects` | Yangi ish |
| POST | `/projects/{id}/outline` | Reja tuzish |
| PATCH | `/projects/{id}` | Reja va sozlamani saqlash |
| POST | `/projects/{id}/generate` | Yaratishni boshlash |
| GET | `/projects/{id}` | Holat va natija |
| GET | `/projects/{id}/files/{tur}` | Vaqtinchalik yuklash havolasi |
| GET | `/packages` | Paketlar |
| POST | `/orders` | Buyurtma |
| POST | `/orders/{id}/receipt` | Chek yuklash |
| POST | `/admin/receipts/{id}/approve` va `/reject` | Tekshirish |

`generate`, `orders` va `approve` takroriy so'rovda ikki marta bajarilmaydi.

---

## 13. Xavfsizlik va maxfiylik

- Telegram `initData` imzosi va muddati **serverda** tekshiriladi. Brauzerdan kelgan ID ga ishonilmaydi
- Talaba faqat o'z ishlari va cheklarini ko'radi
- So'rov limitlari: kirish, reja, yaratish, chek yuklash
- Fayl turi kengaytmasidan emas, mazmunidan tekshiriladi
- Cheklar yopiq omborda, havola qisqa muddatli
- Kalit va tokenlar faqat `.env` da, kod va logda yo'q
- Saqlash muddati: taqdimot fayllari 90 kun, chek rasmlari esa soliq talabiga qarab `[QAROR]`
- Akkaunt o'chirilsa shaxsiy ma'lumot o'chadi, moliyaviy yozuvlar shaxssiz holda qoladi
- Shaxsiy ma'lumotni saqlash joyi bo'yicha O'zbekiston qonuni talabi ishga tushirishdan oldin yurist bilan tekshiriladi
- Kunlik zaxira nusxa va oyda bir marta tiklash sinovi

---

## 14. Sifat talablari

| Talab | Qiymat |
|---|---|
| Mini App ochilishi (4G) | ≤ 2,5 soniya |
| API javobi (AI siz, p95) | ≤ 400 ms |
| Bir vaqtda yaratish | 20 ta, qolgani navbatda |
| Ishlash vaqti | oyiga 99,5% |
| Kirish imkoniyati | WCAG 2.1 AA kontrast |
| Kuzatuv | Xato, navbat va xarajat bo'yicha adminga ogohlantirish |

---

## 15. Marketing

### 15.1. Voronka
Video → bot START → bepul taqdimot → paket → do'st taklifi. Har kanalga alohida `src_` havola beriladi, natija admin panelda ko'rinadi.

### 15.2. Asosiy xabar
**"Himoyani yopdim. Birinchi taqdimot bepul."**

### 15.3. Kanallar
| Kanal | Ish | Chastota |
|---|---|---|
| Instagram Reels, TikTok, Shorts | Bitta video uch joyga | Kuniga 1 |
| Telegram kanal | Maslahat, shablon, yangilik | Haftasiga 3–4 |
| OTM ambassadorlari | 10 ta OTM, sotuvdan foiz | Doimiy |
| Talaba kanallarida reklama | Kichik sinov, keyin yaxshisiga ko'proq | 4-haftadan |

### 15.4. Video standarti
- 9:16, 1080×1920, 15–25 soniya, subtitr bilan
- 0–2 s: muammo · 2–15 s: ilovaning haqiqiy ekrani · oxiri: "Birinchisi bepul"
- Soxta sharh, soxta raqam va ruxsatsiz musiqa yo'q

### 15.5. Birinchi 10 ta video
1. "Ertaga himoya, taqdimot yo'q"
2. Oddiy slayd va bizniki: oldin/keyin
3. Telefonda taqdimot yaratish, to'xtovsiz yozuv
4. Slayddagi 5 ta eng ko'p xato
5. "Mavzuni izohga yozing, tayyorlab beramiz"
6. Titul varag'ini to'g'ri qilish
7. 10 daqiqalik himoyaga nechta slayd kerak?
8. Matn to'la slaydni 3 ta qoida bilan tuzatish
9. Haqiqiy talaba birinchi marta sinaydi (ruxsati bilan)
10. Do'stingni taklif qil, bepul taqdimot ol

### 15.6. O'lchovlar
Ko'rish → START foizi, START → birinchi taqdimot, birinchi taqdimot → to'lov, bitta mijoz narxi (CAC), bir mijozdan tushum, 30 kunda qayta xarid.

**Qoida:** bitta mijozni olib kelish narxi undan tushgan foydadan katta bo'lgan kanal to'xtatiladi.

---

## 16. Bosqichlar

| Bosqich | Natija |
|---|---|
| 0. Tekshirish | 20 talaba bilan suhbat, 5 ta qo'lda sotuv |
| 1. Prototip | Bosiladigan iOS ekranlar, talabalar fikri |
| 2. Yadro | Kirish, reja, yaratish, PPTX/PDF |
| 3. Pul | Paket, chek, bot tasdig'i, admin |
| 4. Sifat | Sinov, xavfsizlik, 8 ta shablon |
| 5. Yopiq sinov | 100 foydalanuvchi |
| 6. Ochilish | Video, ambassador, reklama |

**Davom etish sharti:** yopiq sinovda 100 kishidan kamida 5 tasi to'lasa, 6-bosqichga o'tiladi. Aks holda mahsulot yoki narx o'zgartiriladi.

---

## 17. Qabul mezonlari

- [ ] START bosgan yangi talaba parolsiz ilovaga kiradi
- [ ] Birinchi taqdimot to'lovsiz yaratiladi, ikkinchisida paket ekrani chiqadi
- [ ] Ilovani o'chirib qayta kirgan talabaga bepul taqdimot qayta berilmaydi
- [ ] PPTX PowerPoint'da ochiladi, matni tahrirlanadi
- [ ] 30 ta sinov mavzusida matn slayddan chiqib ketmaydi
- [ ] Yaratish xato bo'lsa kredit qaytadi
- [ ] Chek adminga boradi, ✅ dan keyin kredit qo'shiladi
- [ ] ✅ ikki marta bosilsa kredit bir marta qo'shiladi
- [ ] Begona odam tasdiqlash tugmasidan foydalana olmaydi
- [ ] Rad etilgan chek sababi ko'rinadi va qayta yuborsa bo'ladi
- [ ] Bir talaba boshqasining ishini ocholmaydi
- [ ] Yorug' va tungi rejim iOS va Android'da to'g'ri
- [ ] Barcha matn o'zbek va rus tilida
- [ ] Reklama manbasi statistikada ko'rinadi

---

## 18. Xavflar

| Xavf | Yechim |
|---|---|
| Telegram karta to'lovi uchun cheklaydi | Alohida sayt, Stars, foydalanuvchi bilan qo'shimcha aloqa kanali |
| Soxta chek | Faqat bank tushumiga qarab tasdiqlash, takrorlanmas summa |
| Admin band, chek kutib qoladi | Moderator, ish vaqti, keyin avtomatik to'lov |
| AI noto'g'ri ma'lumot beradi | Manba tekshiruvi, ogohlantirish, tahrirlash |
| AI xarajati oshadi | Limit, xarajat hisobi, arzonroq model |
| Raqobatchi arzonroq | O'zbekcha sifat, OTM formati, dizayn |
| Yozda talab tushadi | Maktab, biznes va konferensiya taqdimotlari |

---

## 19. Egasi hal qiladigan savollar

| № | Savol | Boshlang'ich variant |
|---|---|---|
| 1 | Nomi | ✅ Yopdim. Domen, bot va tovar belgisi hali rasmiylashtirilmagan |
| 2 | Karta to'lovi joyi | Alohida veb-sayt |
| 3 | Narxlar | 5 000 / 19 000 / 15 000 (himoya) so'm |
| 4 | Asosiy rang | Ko'k |
| 5 | Boshlang'ich byudjet | 2 mln so'm, 2 oyga, pullik reklamasiz |
| 6 | Chekni kim tekshiradi, soat nechagacha | Egasi, 08:00–23:00 |
| 7 | AI modeli | Sinovdan keyin |
| 8 | Chek rasmlarini saqlash muddati | Soliq maslahatidan keyin |
