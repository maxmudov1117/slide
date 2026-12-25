# 2-bosqich rejasi: MVP

Holat (2026-12-24): **boshlandi. Egasi avval UI/UX ni so‘radi, hammasi hozircha test rejimida.**

Qarorlar (egasi, 2026-12-24):
- Narx: 1 slayd 700 so‘m. Premium dizayn uchun alohida narx aytilmagan, hozir ikkalasi 700 so‘m, sozlamadan o‘zgaradi.
- Tasdiqlaydigan yagona operator: egasi. Telegram ID va username keyin beriladi.
- Fayl tayyor bo‘lmasa, pul 3 ish kunida to‘liq qaytadi.
- "Yopdim" yozuvi: obunasiz taqdimotda bor, obunada yo‘q.
- Ilova tili: o‘zbek lotin va rus. Slayd tili har buyurtmadan oldin alohida so‘raladi.
- Domen: slaydo.doycha.uz, server bor.
- Shaxsiy ma’lumot (F.I.Sh., OTM, guruh) faqat kurs ishining titul qadamida so‘raladi. Sozlamalarda va slayd buyurtmasida so‘ralmaydi.
- Kurs ishi bo‘limi ilovaga hozirdan qo‘shildi (test rejimida). Fayl tayyorlaydigan qismi 4-bosqichda. Narxi namuna: 1 bet 1 000 so‘m.

Yangi tartib: avval Mini App (5-qadam) test API bilan, keyin 1–4-qadamlar, oxirida 6-qadam.

**Maqsad (TZ 12-bo‘lim):** buyurtma boshidan faylgacha kodga tegmasdan o‘tadi.

```text
/start → Mini App → mavzu → dizayn → AI reja → tasdiqlash
   → adminga xabar → operator "Tasdiqlash" → navbat → PPTX/PDF → bot faylni yuboradi
```

## Nima kiradi, nima kirmaydi

| Kiradi | Kirmaydi (qaysi bosqichda) |
|---|---|
| Slayd buyurtmasi, 6 ta theme | Kurs ishi (4) |
| Reja: tahrirlash, surish, qayta tuzish | Obuna va limitlar (3) |
| Admin chati orqali to‘lov, Stars tayyor, lekin o‘chiq | Referal, bitta slaydni qayta yozish (5) |
| Birinchi taqdimot bepul | Rasmli slayd (manba tanlangach) |
| Mijoz boti va admin bot | Ommaviy xabar yuborish |
| BMI so‘rovi (admin chatiga) | To‘liq web panel |
| Narx, theme va operatorlarni Django admin'da boshqarish | |

Haqiqiy foydalanuvchiga ochilganda ishlamaydigan bo‘lim ko‘rinmasligi kerak: kurs ishi fayli tayyor bo‘lmaguncha u faqat test rejimida turadi.

## Papkalar

```text
backend/apps/
  accounts/   User, StudentProfile, initData, token
  catalog/    Theme, PriceRule
  orders/     Order, Outline, StatusLog, GeneratedFile, holat o‘tishlari
  payments/   Payment, provayderlar: manual_admin, telegram_stars
  decks/      1-bosqichdagi yadro, o‘zgarmaydi
bots/         customer.py, admin.py (aiogram)
miniapp/      React + TypeScript, tokens.css prototipdan
docker-compose.yml   api, worker, beat, bots, postgres, redis, fayl ombori
```

## Buyurtma holatlari

O‘tishlar TZ 7-bo‘limdagidek, bitta funksiya orqali. Har o‘tish bazada qulflanadi va `StatusLog` ga yoziladi.

TZ ga qo‘shimcha kerak:

| Holat | Muammo | Taklif |
|---|---|---|
| Bepul buyurtma | TZ da `outline_ready → queued` faqat obuna bilan | Birinchi bepul taqdimotga ham ruxsat |
| Worker o‘chib qolsa | `generating` da qotib qoladi | 15 daqiqadan keyin navbatga qaytadi, jami 3 urinish |
| `expired` dan keyin pul tushsa | Talaba to‘lagan, buyurtma yopilgan | Operator raqam bo‘yicha topib, qayta ochadi va tasdiqlaydi |
| `done → queued` | Cheksiz qayta tayyorlash mumkin | 2-bosqichda faqat operator qiladi |
| To‘lovdan keyin tahrir | Narx va tarkib farq qiladi | Tasdiqlangach reja, hajm va theme qulflanadi |

## Pul va xavfsizlik qoidalari

- Narx faqat serverda hisoblanadi va buyurtmaga yozib qo‘yiladi. Keyin narx o‘zgarsa, eski buyurtma o‘zgarmaydi.
- "Tasdiqlash" ikki marta yoki ikki operator tomonidan bosilsa ham bitta to‘lov va bitta generatsiya bo‘ladi.
- Operator summa va tarkibni faqat admin botdagi kartadan ko‘radi, mijoz xabaridan emas.
- Admin bot faqat ro‘yxatdagi Telegram ID larga javob beradi, har amal jurnalga tushadi.
- `initData` imzosi va muddati serverda tekshiriladi. Foydalanuvchi faqat o‘z buyurtmasini ko‘radi.
- Karta raqami va chek bazada saqlanmaydi.
- Bepul taqdimot Telegram akkaunt bo‘yicha bir marta. Generatsiya xato bo‘lsa, huquq qaytadi.
- AI xarajati har buyurtma bo‘yicha yoziladi, kunlik chegarada yangi reja to‘xtaydi va admin ogohlantiriladi.

## Ish tartibi

Har qadam oxirida to‘xtayman: natija, testlar va qanday tekshirishingizni yozaman.

| № | Natija | Qanday tekshiriladi |
|---|---|---|
| 1 | Baza, kirish, profil, theme va narx API | pytest: soxta va eskirgan `initData`, begona ma’lumot |
| 2 | Buyurtma, reja, holat o‘tishlari | Har ruxsat etilgan va taqiqlangan o‘tish uchun test |
| 3 | To‘lov interfeysi, admin bot | Parallel "Tasdiqlash", ikki operator, rad etish |
| 4 | Navbat, fayl, mijoz boti | Worker uzilishi, 3 urinish, fayl chatga keladi |
| 5 | Mini App: 8 ta ekran | 360/390/430 px, ikki rejim, prototipdagi tekshiruvlar |
| 6 | Uchidan uchigacha sinov, serverga chiqarish | Haqiqiy telefonda, haqiqiy botda, 5 ta buyurtma |

1–4-qadamlar Gemini kalitisiz soxta AI bilan sinaladi. 6-qadamga kalit, server va domen kerak.

## Kutubxonalar

- TZ da bor: Django, DRF, PostgreSQL, Celery, Redis, aiogram, React, TypeScript, Vite.
- Ruxsat kerak: `psycopg` (PostgreSQL ulagichi), `gunicorn` (server), `boto3` (S3 ombor), `httpx` (bot xabarlari), `vitest` (Mini App testlari).

## Savollar

| № | Savol | Tavsiyam |
|---|---|---|
| 1 | Qaysi slayd narxi: oddiy va premium? | Bitta slayd 500 / 800 so‘m, ya’ni 10 tasi 5 000 / 8 000 |
| 2 | To‘lov qabul qiladigan admin username'i va ish vaqti? | Alohida akkaunt, 08:00–23:00 |
| 3 | Operatorlar kim? | Boshida faqat egasi |
| 4 | Pul qaytarish qoidasi? | Fayl tayyor bo‘lmasa to‘liq, 3 ish kunida |
| 5 | Bepul taqdimotda belgi bo‘ladimi? | Oxirgi slaydda kichik "Yopdim" yozuvi |
| 6 | Interfeys tillari? | Boshida o‘zbek lotin va rus, kirill keyin |
| 7 | Server va domen bormi? | O‘zbekistondagi VPS, `yopdim.uz` |

2–3 va 7-savollar 3- va 6-qadamgacha kutishi mumkin. 1-savol test narxi bilan boshlanadi va admin'dan o‘zgaradi.

### Narx tavsiyasi asosi

- slide.uz da 10 slayd 5 000 so‘m edi (2026-12-22 da ko‘rilgan). TZ dagi 15 000 so‘m bozordan 3 barobar qimmat.
- AI matni taxminan 1 000–1 500 so‘m `[TAXMIN]`. 5 000 so‘mdan server va soliqdan oldin taxminan 3 500 so‘m qoladi.
- Bepul taqdimot ham shuncha turadi. 10 kishidan bittasi 8 000 so‘mdan to‘lasa, 10 ta bepulning AI xarajati (10 000–15 000 so‘m) qoplanmaydi. Shuning uchun bepul taqdimot arzon modelda yoki kamroq slaydda bo‘lishi kerak. Gemini sinovi buni aniqlaydi.

## Asosiy xavflar

| Xavf | Chora |
|---|---|
| Telegram admin chati orqali to‘lov uchun botni cheklaydi | Stars provayderi shu bosqichda yoziladi va sinaladi, sozlamadan yoqiladi. Baza har kuni zaxiralanadi |
| Operator kechikadi, talaba ketib qoladi | 15 daqiqadan keyin eslatma, ish vaqti to‘lov ekranida ko‘rinadi |
| Bepul taqdimot foydani yeydi | Arzon model, kunlik chegara, konversiyani o‘lchash |
| Server O‘zbekistondan tashqarida | Shaxsiy ma’lumot talabini yurist bilan tekshirish |

## Tugagan hisoblanadi, agar

- [ ] 5 ta haqiqiy buyurtma `/start` dan faylgacha kodga tegmasdan o‘tsa
- [ ] Takroriy "Tasdiqlash" ikkinchi generatsiya boshlamasa
- [ ] Generatsiya xatosida bepul huquq yoki to‘lov yo‘qolmasa
- [ ] Mini App iOS, Android va Telegram Desktop'da ishlasa
- [ ] Zaxira nusxadan tiklash bir marta sinalsa
- [ ] pytest va Mini App testlari o‘tsa
