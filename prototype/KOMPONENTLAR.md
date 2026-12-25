# Komponentlar va holatlari

| Komponent | Klass | Holatlari |
|---|---|---|
| Yuqori panel (shisha) | `.top.glass` | oddiy, kontent ustida, shishasiz zaxira |
| Tab bar (shisha) | `.tabs.glass` | tanlangan, tanlanmagan, bosilgan |
| Suzuvchi tugma (shisha) | `.float.glass` | dizayn tanlanganda chiqadi |
| Sheet (shisha) | `.sheet.glass` | ochilish, surib yopish, Escape, tashqarini bosish |
| Asosiy tugma | `.btn.pri` | oddiy, bosilgan, fokus. Ekranda bitta |
| Ikkinchi tugma | `.btn.sec-b` | oddiy, bosilgan, fokus |
| Slayd preview | `.slide` | 6 oila × 4 tur, tanlangan ramka |
| Oila filtri | `.chip` | tanlangan, tanlanmagan |
| Tavsiyalar qatori | `.rail > .rec` | oddiy, tanlangan |
| Obuna qatori | `.list .lim` | faol, obuna yo‘q, yuklanmoqda, xato |
| Buyurtma qatori | `.list .row` | kutilmoqda, tayyor, bo‘sh, yuklanmoqda, xato |
| Xabar bloki | `.msg` | xato, bo‘sh |
| Skeleton | `.sk` | jonli, animatsiyasiz |

| Matn maydoni | `.field` | bo‘sh, to‘ldirilgan, fokus, xato, belgi hisoblagichi |
| Qadam ko‘rsatkichi | `.steps` | bajarilgan, qolgan |
| Miqdor tanlash | `.stepper`, `range` | oddiy, chegarada o‘chiq (5 va 30) |
| Segment | `.seg` | tanlangan, tanlanmagan |
| Ro‘yxatdan tanlash | `.select` + sheet | yopiq, ochiq, tanlangan |
| Yoqish tugmasi | `.sw` | yoqilgan, o‘chirilgan |
| Narxli tugma | `.float .price` | sahifabay narx, obunadan yechish |
| Reja bandi | `.oi` | oddiy, qulflangan, tahrirda, surilmoqda, o‘chirilgan (qaytarish bilan) |
| Xabar ko‘rinishi | `.bubble` | slayd, kurs ishi, obuna |
| Holat chizig‘i | `.track` | o‘tgan, hozirgi, kutilayotgan, xato |
| Titul varag‘i | `.page.big` | profildan to‘lgan, profil yo‘q |
| Tarif | `.row.plan` | tanlangan, tanlanmagan |
| Ogohlantirish | `.note` | oddiy, xato |
| Qisqa xabar | `.toast` | oddiy, "Qaytarish" bilan |

## Ekranlar

| Ekran | Yuklanish | Bo‘sh | Xato |
|---|---|---|---|
| Bosh sahifa | bor | buyurtma va obuna yo‘q | qayta urinish |
| Slayd formasi | bor | bo‘sh maydonlar | maydon xatosi |
| Dizayn galereyasi | bor | oilada dizayn yo‘q | qayta urinish |
| Reja | "Reja tuzilmoqda" | band yo‘q | tuzilmadi |
| To‘lov | bor | to‘lanadigan buyurtma yo‘q | chat ochilmadi, nusxalash |
| Buyurtma holati | bor | topilmadi | yangilanmadi, yana 6 ta buyurtma holati |
| Kurs ishi formasi | bor | profil yo‘q | maydon xatosi |
| Buyurtmalarim | bor | buyurtma yo‘q | qayta urinish |
| Obuna | bor | tarif yo‘q | qayta urinish |
| Profil | bor | to‘ldirilmagan | qayta urinish |

## Tekshirish sahifalari

- `check.html`: 402 ko‘rinishda (360/390/430 px, ikki rejim) toshish, tugma o‘lchami, kontrast va bitta asosiy tugma qoidasi
- `flow.html`: talaba yo‘lini bosib chiqadi, 29 ta tekshiruv
- `sheet.html`: bir nechta ekranni yonma-yon ko‘rsatadi

Ijodiy theme'dagi yirik raqamlar bo‘yicha 4 ta "toshdi" yozuvi noto‘g‘ri signal: shrift qutisi chiqadi, raqamning o‘zi slayd ichida.
Slayd ichidagi matn kontrasti avtomatik o‘lchanmaydi.
