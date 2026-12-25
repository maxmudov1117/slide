# Slayd Mini App MVP: texnik topshiriq
Dec 24, 2026 · @Bekmurod
MVP bitta ishni oxirigacha bajaradi: talaba Mini App’da slayd buyurtma qiladi, admin chatida to’laydi va tayyor faylni botdan oladi.
## 1. MVP doirasi
MVP faqat slayd sotadi va pul to’lashga tayyor mijoz bor-yo’qligini tekshiradi. Umumiy talablar asosiy TZda, farq chiqsa MVP uchun shu hujjat ustun.
| Kiradi | Kirmaydi |
| Slayd: PPTX yoki PDF, 5–30 ta slayd | Kurs ishi (ekranda “Tez orada”) |
| 6 ta theme, har oiladan bittadan | Qolgan 24 ta theme |
| AI reja va uni tahrirlash | Tayyor slaydni ilova ichida tahrirlash |
| Sahifabay to’lov, admin chati orqali | Oylik obuna, Telegram Stars |
| Admin bot va Django admin | Alohida web panel |
| BMI uchun admin chatiga havola | BMI’ni avtomatik yozish |
Boshlash sharti: 1-bosqich topshirilgan, ya’ni theme va JSON’dan PPTX hamda PDF server buyrug’i bilan xatosiz chiqadi.
MVP muvaffaqiyati birinchi 50 ta to’langan buyurtmada o’lchanadi:
- Tasdiqlangan rejalarning kamida 20% i to’lovga aylanadi.
- To’langan buyurtmalarning kamida 95% i qo’lda aralashuvsiz fayl bo’lib chiqadi.
- Ish vaqtida to’lovni tasdiqlash medianasi 10 daqiqadan oshmaydi.
- Pul qaytarish 5% dan oshmaydi.
Bu raqamlar boshlang’ich maqsad, birinchi natijalardan keyin qayta ko’riladi.
## 2. Buyurtma jarayoni
To’lov barcha ma’lumot kiritilib, reja tasdiqlangandan keyingina so’raladi. Generatsiya operator tasdig’isiz boshlanmaydi.
- Mijoz botda /start bosadi va Mini App’ni ochadi.
- Mijoz fan, mavzu, slaydlar soni, til, format va theme’ni tanlaydi.
- Tizim narxni hisoblaydi va AI reja tuzadi.
- Mijoz rejani tahrirlaydi va tasdiqlaydi.
- Tizim narxni qotiradi, buyurtma raqamini beradi, admin botga karta yuboradi.
- Mijoz “Adminga yozish”ni bosadi, tayyor xabarni yuboradi, kartaga to’laydi va chekni tashlaydi.
- Operator pul tushganini bankda tekshiradi va admin botda tasdiqlaydi.
- Tizim faylni tayyorlaydi va mijozga bot orqali yuboradi.
Mijoz Mini App’ni istalgan qadamda yopsa ham buyurtma saqlanadi va “Buyurtmalarim”dan davom etadi.
## 3. Mini App ekranlari
MVP’da 8 ta ekran bor. Har birida yuklanish, bo’sh va xato holati chiziladi, asosiy tugma bittadan oshmaydi.
| Ekran | Tarkibi | Asosiy amal |
| E1. Bosh sahifa | Slayd kartasi, BMI havolasi, “Kurs ishi: tez orada”, oxirgi 3 buyurtma | Slayd tayyorlash |
| E2. Ma’lumotlar | Fan, mavzu, slaydlar soni, til, format, qo’shimcha ma’lumot, narx | Davom etish |
| E3. Theme | 6 ta theme, fanga mosi birinchi, 4 slaydli katta preview | Shu theme’ni tanlash |
| E4. Reja | Slaydlar ro’yxati, tahrirlash, qayta tuzish, narx | Rejani tasdiqlash |
| E5. To’lov | Buyurtma raqami, summa, yuboriladigan xabar, 3 qadamli yo’riqnoma | Adminga yozish |
| E6. Buyurtma | Holat bosqichlari, ma’lumotlar, xato yoki rad sababi | Holatga qarab o’zgaradi |
| E7. Buyurtmalarim | Ro’yxat, holat bo’yicha filtr | Buyurtmani ochish |
| E8. Profil | F.I.Sh., OTM, guruh, ilova tili, ma’lumotlarni o’chirish | Saqlash |
E2 maydonlari
| Maydon | Qoida | Xato matni |
| Fan | 2–100 belgi, oxirgi kiritilganlar taklif qilinadi | Fan nomini kiriting |
| Mavzu | 5–250 belgi | Mavzuni to’liqroq yozing |
| Slaydlar soni | 5–30, standart 10, titul hisobga kiradi | 5 tadan 30 tagacha tanlang |
| Til | O’zbek lotin, o’zbek kirill, rus, ingliz | Tilni tanlang |
| Format | PPTX (standart) yoki PDF | Formatni tanlang |
| Qo’shimcha ma’lumot | Ixtiyoriy, 1000 belgigacha | 1000 belgidan oshmasin |
E6 dagi asosiy amal
| Holat | Ko’rinadigan matn | Tugma |
| To’lov kutilmoqda | Chekni yuborgan bo’lsangiz, tasdiqni kuting | Adminga yozish |
| Navbatda, tayyorlanmoqda | Tayyor bo’lgach bot yuboradi, oynani yopsangiz bo’ladi | Yo’q |
| Tayyor | Slaydingiz tayyor | Yuklab olish |
| Xato | Tayyorlashda xato bo’ldi, pulingiz yo’qolmaydi | Adminga yozish |
| Rad etildi | Operator yozgan sabab | Qayta yuborish |
| Muddati o’tdi | 48 soat ichida to’lov tasdiqlanmadi | To’lovni davom ettirish |
Titulga F.I.Sh., OTM va guruh tushishi uchun ilova ularni E2 dan oldin bir marta so’raydi. Mijoz o’tkazib yuborsa, titulda bu qatorlar chiqmaydi.
Barcha matnlar uch tilda (o’zbek lotin, o’zbek kirill, rus) lug’at faylida saqlanadi, kod ichiga yozilmaydi.
## 4. Reja
Reja mijoz ko’radigan bepul natija, u to’lovdan oldin ishonch hosil qiladi. Har slayd uchun sarlavha va 1–2 qatorli mazmun ko’rsatiladi.
- Reja fonda tuziladi, ilova natijani har 2 soniyada so’raydi. 60 soniyada kelmasa, xato va “Qayta urinish” chiqadi.
- Birinchi slayd doim titul, oxirgisi doim xulosa. Ularni o’chirib yoki surib bo’lmaydi.
- Mijoz sarlavha va mazmunni o’zgartiradi, slaydni suradi, qo’shadi yoki o’chiradi.
- Slayd qo’shilsa yoki o’chirilsa, son va narx darhol yangilanadi. 5–30 chegarasi saqlanadi.
- Tahrir 800 ms to’xtashdan keyin avtomatik saqlanadi.
- Bitta buyurtmada reja 3 martagacha qayta tuziladi, bir mijozga kuniga jami 5 ta yangi reja beriladi.
- Qayta tuzish qo’lda qilingan o’zgarishlarni o’chirishi haqida oldindan ogohlantiriladi.
- Tasdiqlangan reja qotadi. O’zgartirish uchun mijoz to’lovdan oldin “Rejaga qaytish”ni bosadi.
Mavzu zararli yoki noqonuniy bo’lsa, reja tuzilmaydi va mijozga mavzuni o’zgartirish taklif qilinadi.
## 5. Narx va to’lov
Narxni faqat server hisoblaydi va reja tasdiqlanganda qotiradi. Keyin narx jadvali o’zgarsa ham shu buyurtma summasi o’zgarmaydi.
Narx qoidasi: slaydlar oralig’i va theme turi (oddiy yoki premium) bo’yicha bitta summa. Qoidalar Django admin’da tahrirlanadi, oraliqlar kesishsa yoki bo’sh joy qolsa, saqlanmaydi.
Admin chatiga yuboriladigan xabar
Assalomu alaykum!
Menga 💎 Premium taqdimot kerak: 10 ta slayd (15 000 so'm).

🆔 Buyurtma: SL-1042
📚 Fan: Biologiya
📝 Mavzu: Fotosintez
🌐 Til: O'zbek (lotin)
🎨 Theme: Tabiat 01
📄 Format: PPTX
ℹ️ Qo'shimcha ma'lumot: 3 ta jadval bo'lsin
- Havola https://t.me/<admin>?text=<xabar> ko’rinishida, openTelegramLink() orqali ochiladi. Matn UTF-8 da URL-kodlanadi.
- Mavzu 150, qo’shimcha ma’lumot 300 belgidan keyin “...” bilan qisqaradi. To’liq matn buyurtmada turadi.
- Havola ochilmasa, “Xabarni nusxalash” tugmasi va admin username’i ko’rinadi.
- Karta raqami ilovada chiqmaydi, uni operator chatda yuboradi.
- Bir mijozda bir vaqtda ko’pi bilan 3 ta to’lov kutayotgan buyurtma bo’ladi.
Operator qoidasi
- Summa va tarkibni faqat admin bot kartasidan oladi, chatdagi matnga tayanmaydi.
- Pul bank ilovasida ko’ringandan keyin tasdiqlaydi, chek rasmi yetarli emas.
- Summa kam bo’lsa, tasdiqlamaydi va farqini so’raydi. Ortiq bo’lsa, farqini qaytaradi.
Pul qaytarish: fayl texnik sabab bilan chiqmasa, to’liq qaytariladi. Pulni operator bankda qaytaradi, keyin admin botda belgilaydi.
## 6. Admin bot
Operator butun kunlik ishini shu botda qiladi. Bot yopiq operatorlar guruhida va shaxsiy chatda ishlaydi, faqat ro’yxatdagi telegram_id larga javob beradi.
Yangi buyurtma kartasi
🆕 SL-1042 · 15 000 so'm
Mijoz: Aziza K. (@aziza)
Slayd: 10 ta, PPTX, Tabiat 01 (premium)
Fan: Biologiya
Mavzu: Fotosintez
Yaratildi: 24.12.2026 21:40

[ Tasdiqlash ]  [ Rad etish ]
[ Mijoz profili ]  [ Rejani ko'rish ]
- Tasdiqlash ikki qadamli: “15 000 so’m hisobga tushdimi?” degan savolga “Ha, tushdi” bosiladi.
- Rad etish sabab so’raydi: pul tushmagan, summa kam, noto’g’ri chek yoki boshqa (matn yoziladi).
- Karta holat o’zgarganda yangilanadi va kim, qachon bosgani yoziladi.
- Ikki operator bir vaqtda bossa, birinchisi o’tadi. Ikkinchisiga “Allaqachon tasdiqlangan” chiqadi.
- 15 daqiqa kutgan karta uchun ish vaqtida bir marta eslatma keladi.
| Buyruq | Natija |
| /kutilmoqda | To’lov kutayotgan buyurtmalar, eng eskisi birinchi |
| /xatolar | Muvaffaqiyatsiz generatsiyalar, “Qayta ishga tushirish” va “Pul qaytarildi” tugmalari |
| /bugun | Buyurtmalar soni, tushum, tayyor, xato va qaytarilganlar |
| SL-1042 | Shu buyurtma kartasi |
Django admin: narxlar, theme’lar, operatorlar, mijozni bloklash, bot va admin username’i, ish vaqti, buyurtma jurnali. Operator Django admin’ga kirmaydi, u faqat superadmin uchun.
## 7. Holatlar va o’tishlar
Holat faqat bitta servis funksiyasi orqali o’zgaradi. Jadvalda yo’q o’tish 409 invalid_transition qaytaradi.
| Qayerdan | Qayerga | Kim | Shart |
| draft | outline_ready | Tizim | Reja muvaffaqiyatli tuzildi |
| outline_ready | draft | Mijoz | E2 ma’lumotlari o’zgardi, reja eskirdi |
| outline_ready | awaiting_payment | Mijoz | Reja tasdiqlandi, narx qotdi |
| awaiting_payment | outline_ready | Mijoz | “Rejaga qaytish”, eski to’lov yozuvi bekor bo’ladi |
| awaiting_payment | queued | Operator | Pul tushgani tasdiqlandi |
| awaiting_payment | rejected | Operator | Sabab yozildi |
| awaiting_payment | expired | Tizim | 48 soat o’tdi |
| rejected, expired | awaiting_payment | Mijoz, operator | Qayta yuborildi, narx o’zgarmaydi |
| queued | generating | Tizim | Worker vazifani oldi |
| generating | done | Tizim | Fayl tekshiruvdan o’tdi va saqlandi |
| generating | failed | Tizim | 3 urinish ham xato |
| failed | queued | Operator | Qayta ishga tushirish |
| failed, done | refunded | Operator | Pul bankda qaytarildi |
| done | queued | Operator | Sifat shikoyati, bepul qayta tayyorlash |
Har o’tish StatusLog ga kim, qachon va sababi bilan yoziladi. O’tish vaqtida buyurtma select_for_update() bilan bloklanadi, Celery vazifasi transaction.on_commit() dan keyin yuboriladi.
## 8. Mijoz boti xabarlari
Bot faqat mijoz kutayotgan voqealarda yozadi. Reklama xabarlari MVP’da yo’q.
| Voqea | Xabar | Tugma |
| /start | Mavzuni yozing, slaydni biz tayyorlaymiz | Ilovani ochish |
| To’lov tasdiqlandi | SL-1042: to’lov qabul qilindi, slayd tayyorlanmoqda | Holatni ko’rish |
| Rad etildi | SL-1042: to’lov tasdiqlanmadi. Sabab: … | Adminga yozish |
| Tayyor | SL-1042 tayyor. Fakt va raqamlarni topshirishdan oldin tekshiring | Fayl ilova qilinadi |
| Xato | SL-1042 tayyorlanmadi, operator xabardor. Pulingiz yo’qolmaydi | Adminga yozish |
| 24 soat to’lanmadi | SL-1042 sizni kutmoqda, yana 24 soat saqlanadi | To’lovni davom ettirish |
Mijoz botga yozishga ruxsat bermagan bo’lsa, E4 da requestWriteAccess() so’raladi. Rad etsa, fayl faqat E6 dan yuklanadi va bu unga aytiladi.
## 9. Ma’lumotlar modeli
Pul butun so’mda (PositiveIntegerField), vaqt UTC’da saqlanadi va Toshkent vaqtida ko’rsatiladi.
| Model | Maydonlar | Cheklov |
| User | telegram_id, username, first_name, language, can_write, is_blocked | telegram_id yagona |
| Profile | user, full_name, university, group | user bilan 1:1 |
| Operator | telegram_id, name, is_active | telegram_id yagona |
| Theme | code, family, name, tier, version, package_key, subjects, is_active, sort | code yagona |
| PriceRule | min_slides, max_slides, tier, amount, is_active | Oraliqlar kesishmaydi |
| Order | public_id (UUID), number, user, product, subject, topic, slides_count, language, output_format, extra, theme, theme_version, price, status, awaiting_since | number yagona; (user, status) indeks |
| Outline | order, items (JSON), status, regenerations, approved_at | order bilan 1:1 |
| Payment | order, provider, amount, status, operator, decided_at, reject_reason | Bitta buyurtmada bitta faol to’lov |
| GenerationJob | order, attempt, status, error_code, tokens_in, tokens_out, cost, started_at, finished_at | (order, attempt) yagona |
| GeneratedFile | order, format, storage_key, size, sha256, expires_at |  |
| StatusLog | order, from_status, to_status, actor_type, actor_id, reason, created_at | Faqat qo’shiladi |
| Event | user, order, name, data (JSON), created_at | (name, created_at) indeks |
- Payment.status: pending, confirmed, rejected, void, refunded.
- Order.number PostgreSQL sequence’dan olinadi, SL- old qo’shimchasi bilan ko’rsatiladi.
- theme_version buyurtmada qotadi, theme keyin yangilansa ham qayta generatsiya o’sha versiyada ishlaydi.
- product va provider maydonlari kurs ishi hamda Stars keyin migratsiyasiz qo’shilishi uchun hozirdan bor.
## 10. API
Barcha yo’llar /api/v1/ ostida va JWT talab qiladi, auth va health bundan mustasno. {id} o’rnida ketma-ket raqam emas, public_id turadi.
| Metod va yo’l | Vazifa | View |
| POST auth/telegram/ | initData ni tekshirib token berish | APIView |
| GET, PATCH, DELETE me/ | Profil, til, ma’lumotni o’chirish | RetrieveUpdateDestroyAPIView |
| GET themes/?subject= | Faol theme’lar, mosi birinchi | ListAPIView |
| POST price/ | Narx hisoblash | APIView |
| GET, POST orders/ | Ro’yxat, yangi buyurtma | ListCreateAPIView |
| GET, PATCH, DELETE orders/{id}/ | Ko’rish; to’lovgacha o’zgartirish va o’chirish | RetrieveUpdateDestroyAPIView |
| POST orders/{id}/outline/generate/ | Reja tuzish, 202 qaytaradi | APIView |
| GET, PATCH orders/{id}/outline/ | Rejani olish va tahrirlash | RetrieveUpdateAPIView |
| POST orders/{id}/checkout/ | Rejani tasdiqlash, narxni qotirish | APIView |
| POST orders/{id}/reopen/ | Rejaga qaytish yoki muddati o’tganni tiklash | APIView |
| GET orders/{id}/file/ | 10 daqiqalik yuklab olish havolasi | APIView |
| GET health/ | Baza, Redis va ombor holati | APIView |
POST orders/{id}/checkout/ javobi
{
  "number": "SL-1042",
  "status": "awaiting_payment",
  "amount": 15000,
  "currency": "UZS",
  "expires_at": "2026-12-26T16:40:00Z",
  "payment": {
    "provider": "manual_admin",
    "admin_username": "<admin>",
    "message": "Assalomu alaykum! ...",
    "url": "https://t.me/<admin>?text=..."
  }
}
Takroriy checkout so’rovi yangi to’lov yaratmaydi, o’sha javobni qaytaradi.
Xato formati
{"code": "outline_limit", "message": "Bugungi reja limiti tugadi", "fields": {}}
| HTTP | Kod | Qachon |
| 400 | validation_error | Maydon noto’g’ri, fields to’ldiriladi |
| 401 | auth_invalid | initData yoki token yaroqsiz |
| 403 | user_blocked | Mijoz bloklangan |
| 404 | not_found | Buyurtma yo’q yoki boshqa mijozniki |
| 409 | invalid_transition | Holat bu amalga ruxsat bermaydi |
| 409 | too_many_pending | 3 ta to’lov kutayotgan buyurtma bor |
| 429 | outline_limit | Reja limiti tugadi |
| 503 | ai_unavailable | AI provayder javob bermayapti |
Ruxsatlar get_permissions(), buyurtma egasi get_queryset() orqali cheklanadi. Holat o’zgarishi va narx view’da emas, services.py da.
## 11. Fon vazifalar
Barcha vazifalar qayta ishga tushsa ham natijani ikkilantirmaydi. Worker o’chib qolsa, vazifa navbatga qaytadi.
| Vazifa | Navbat | Chegara va qayta urinish |
| generate_outline | outline | 60 soniya, 2 qayta urinish |
| generate_deck | slides | 5 daqiqa, 30 va 120 soniyadan keyin qayta urinish |
| convert_pdf | convert | 90 soniya, LibreOffice har worker’da alohida profil bilan |
| send_file | notify | 5 qayta urinish, Telegram retry_after hisobga olinadi |
| expire_orders | beat | Har 10 daqiqada |
| remind_pending | beat | Har 5 daqiqada, har eslatma bir marta |
| delete_old_files | beat | Har kuni, 30 kundan eski fayllar |
generate_deck qadamlari
- Tasdiqlangan reja va qotgan theme versiyasini oladi.
- AI’dan slaydlar JSON’ini so’raydi va sxema bo’yicha tekshiradi.
- 1-bosqichdagi renderer bilan PPTX yasaydi, kerak bo’lsa PDF’ga o’giradi.
- Faylni tekshiradi: ochiladi, slaydlar soni to’g’ri, bo’sh placeholder yo’q, matn toshmagan.
- Omborga saqlaydi, done qiladi va send_file ni chaqiradi.
Fayl Telegram’ga yuborilmasa ham buyurtma done bo’lib qoladi, mijoz uni E6 dan yuklaydi.
Har chaqiriqning token soni va xarajati GenerationJob ga yoziladi, bitta slayd tannarxi shundan chiqadi.
## 12. Xavfsizlik, kuzatuv va server
Xavfsizlik
- initData HMAC imzosi serverda tekshiriladi, auth_date 1 soatdan eski bo’lsa rad etiladi. JWT 12 soat amal qiladi.
- So’rov cheklovi: bir mijozga daqiqasiga 60 ta, auth uchun bir IP’dan 20 ta.
- Bot webhook’lari maxfiy token bilan tekshiriladi.
- Admin bot har tugma bosilganda operator ro’yxatini qayta tekshiradi.
- Django admin alohida manzilda, ikki bosqichli kirish bilan.
- Karta raqami, chek rasmi, bot tokeni va F.I.Sh. log’ga yozilmaydi.
- AI’ga F.I.Sh., OTM va Telegram ma’lumoti yuborilmaydi, titulni server to’ldiradi.
- Mijoz ma’lumotini o’chirsa, profil va fayllar o’chadi, to’lov yozuvi shaxssizlantirilib qoladi.
Kuzatiladigan voqealar: app_open, form_done, outline_ready, outline_approved, admin_chat_opened, payment_confirmed, deck_done, file_downloaded. 1-bo’limdagi ko’rsatkichlar shulardan hisoblanadi.
Ogohlantirish superadmin’ga boradi, agar:
- Navbatdagi vazifa 10 daqiqadan ortiq kutsa.
- Bir soatda 3 ta generatsiya xato bilan tugasa.
- Kunlik AI xarajati belgilangan chegaraning 80% iga yetsa. 100% da yangi rejalar to’xtaydi, to’langan buyurtmalar davom etadi.
- Zaxira nusxa olinmasa.
Server
- Docker Compose: web, bot, worker, convert, beat, postgres, redis, nginx.
- staging va production alohida bot tokeni, baza va ombor bilan ishlaydi.
- CI: ruff, pytest, TypeScript tekshiruvi, build. Xato bo’lsa, deploy to’xtaydi.
- Baza har kuni boshqa serverga zaxiralanadi va 14 kun saqlanadi. Ishga tushirishdan oldin bir marta tiklab ko’riladi.
## 13. Sinov va qabul mezonlari
MVP quyidagi ssenariylarning hammasi staging da o’tganda qabul qilinadi. T1–T9 avtomatik test bilan ham yopiladi.
| № | Ssenariy | Kutilgan natija |
| T1 | To’liq yo’l: forma, reja, to’lov, tasdiq | Fayl botga keladi, holat done |
| T2 | Ikki operator bir vaqtda tasdiqlaydi | Bitta generatsiya, ikkinchisiga xabar |
| T3 | checkout ikki marta yuboriladi | Bitta to’lov yozuvi |
| T4 | Mijoz xabardagi summani o’zgartiradi | Operator kartasida to’g’ri summa |
| T5 | Boshqa mijozning buyurtmasi ochiladi | 404 |
| T6 | initData soxta yoki eski | 401 |
| T7 | AI 3 marta xato JSON qaytaradi | failed, mijoz va operator xabardor |
| T8 | 48 soat to’lanmaydi, keyin tiklanadi | expired, so’ng o’sha narxda awaiting_payment |
| T9 | Generatsiya paytida worker o’chadi | Vazifa davom etadi, fayl bitta |
| T10 | Mijoz botni bloklagan | Fayl E6 dan yuklanadi |
| T11 | 30 ta slayd, eng uzun matnlar, kirill | Matn toshmaydi, harflar buzilmaydi |
| T12 | 20 ta buyurtma bir vaqtda tasdiqlanadi | Hammasi 30 daqiqada tugaydi |
Qurilmalar: iPhone, o’rta darajadagi Android va Telegram Desktop, yorug’ va qorong’i rejimda.
Fayl: PPTX PowerPoint, Google Slides va telefonda ochiladi, matn, jadval va grafik tahrirlanadi.
Kod: holat o’tishlari va narx hisoblash 100% test bilan qoplangan, OpenAPI hujjati va README bor.
## 14. Ish tartibi va ishga tushirish
Ish 6 qismga bo’linadi, har biri alohida ko’rib chiqiladi va oldingisi qabul qilinmaguncha keyingisi boshlanmaydi.
- Poydevor: loyiha tuzilmasi, modellar, migratsiyalar, Telegram kirishi, CI.
- Buyurtma va reja: API, narx, AI reja, limitlar.
- To’lov va admin bot: holat mashinasi, kartalar, tasdiqlash, jurnal.
- Generatsiya: 1-bosqich rendererini navbatga ulash, tekshiruv, faylni yuborish.
- Mini App: 8 ta ekran, uch til, barcha holatlar.
- Mustahkamlash: 13-bo’lim sinovlari, ogohlantirishlar, zaxira, production.
Mijozlarga chiqarish
- Yopiq sinov: 5–10 ta tanish talaba, bepul. Har fayl qo’lda ko’riladi.
- Cheklangan sotuv: birinchi 50 ta to’langan buyurtma. Har kuni xatolar va shikoyatlar ko’riladi.
- Ochiq sotuv: 1-bo’limdagi ko’rsatkichlar bajarilsa.
Ochiq sotuvdan oldin bot tavsifida narx, pul qaytarish qoidasi, maxfiylik matni va aloqa uchun username turishi kerak.
## 15. Xavflar va ochiq savollar
Eng katta xavf to’lov usulida: Telegram raqamli xizmatlar uchun faqat Stars talab qiladi, admin chati orqali karta bu talabga mos kelmaydi va bot bloklanishi mumkin.
| Xavf | Chora |
| Bot bloklanadi | To’lov provayderi almashtiriladi, mijoz va buyurtmalar bazasi botdan mustaqil |
| Soxta chek | Faqat bankdagi tushum bo’yicha tasdiqlash |
| Operator band, mijoz kutadi | Ish vaqti E5 da ko’rinadi, 15 daqiqalik eslatma |
| AI noto’g’ri fakt yozadi | Tasdiqlanmagan raqamga “[manba kerak]”, topshirishda ogohlantirish |
| Tekin rejalar xarajatni oshiradi | Kunlik limitlar va AI xarajat chegarasi |
Boshlashdan oldin aniqlanadi
- ☐ Bot nomi va username’i
- ☐ To’lov qabul qiladigan admin username’i va ish vaqti
- ☐ Narx jadvali: slaydlar oralig’i, oddiy va premium
- ☐ 6 ta theme’dan qaysilari premium
- ☐ AI provayder va kunlik xarajat chegarasi
- ☐ Server va fayl ombori
- ☐ Sifat shikoyatida bepul qayta tayyorlash necha marta
