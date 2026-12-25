import { cyrillicDict } from './cyrl'
import type { AppLang, DeckLang, Family, Status } from './api'

const ruCount = (n: number, one: string, few: string, many: string) => {
  const a = n % 100, b = n % 10
  return `${n} ${a > 10 && a < 20 ? many : b === 1 ? one : b > 1 && b < 5 ? few : many}`
}

const uz = {
  back: 'Orqaga', close: 'Yopish', next: 'Davom etish', retry: 'Qayta urinish', cancel: 'Bekor qilish', undo: 'Qaytarish', all: 'Hammasi',
  sum: 'so‘m', free: 'Bepul', optional: 'ixtiyoriy', testMode: 'Test rejimi',
  slides: (n: number) => `${n} slayd`,
  pages: (n: number) => `${n} bet`,
  tabs: { home: 'Asosiy', make: 'Yaratish', orders: 'Buyurtma', settings: 'Profil' },
  welcome: { title: 'Mavzu sizdan, slayd bizdan', text: 'Reja, matn va dizayn bir joyda. PowerPoint faylini o‘zingiz ham tahrirlaysiz.', start: 'Boshlash', lang: 'Ilova tili' },
  home: {
    title: 'Slaydni 2 daqiqada buyurtma qiling', text: 'Mavzuni yozing, dizayn tanlang, rejani tasdiqlang.', order: 'Slayd tayyorlash',
    priceNote: (p: string) => `10 ta slayd ${p}`, freeNote: 'Birinchisini bepul ko‘ring, 10 slaydgacha', other: 'Boshqa ishlar', busy: (n: number) => `${n} ta buyurtma jarayonda`, calm: 'Mavzu sizdan, slayd bizdan', what: 'Nima tayyorlaymiz?', slidesX: '5–30 slayd, PowerPoint yoki PDF',
    designs: 'Dizaynlar', recent: 'Oxirgi buyurtmalar', thesis: 'BMI (diplom ishi)', thesisText: 'Shartlari admin bilan kelishiladi',
    empty: 'Hali buyurtma yo‘q. Birinchisi shu yerda chiqadi.',
  },
  form: {
    title: 'Yangi slayd', s1: 'Mavzuni yozing', s2: 'Hajm va fayl', lang: 'Slayd qaysi tilda bo‘lsin?', subject: 'Fan', subjectPh: 'Masalan, Biologiya',
    topic: 'Mavzu', topicPh: 'Masalan, Fotosintez bosqichlari', topicHint: 'Aniq mavzu yaxshiroq reja beradi', count: 'Slaydlar soni', withTitle: 'titul bilan',
    less: 'Bitta kamaytirish', more: 'Bitta ko‘paytirish', file: 'Fayl turi', pptx: 'PowerPoint', pptxHint: 'tahrirlanadi', pdf: 'PDF', pdfHint: 'chop etishga',
    recent: 'Oxirgi fanlar', extra: 'Qo‘shimcha ma’lumot', extraPh: 'Masalan, 3 ta jadval bo‘lsin', toDesign: 'Dizayn tanlash', errSubject: 'Fan nomini kiriting', errTopic: 'Mavzuni to‘liqroq yozing',
  },
  design: {
    title: 'Dizayn tanlash', fit: (s: string) => `${s} uchun mos`, every: 'Barcha dizaynlar', premium: 'Premium', simple: 'Oddiy', pick: 'Shu dizaynni tanlash',
    subjects: 'Mos fanlar', emptyT: 'Bu oilada dizayn yo‘q', emptyX: 'Boshqa oilani tanlang.', errT: 'Dizaynlar yuklanmadi', makeOutline: 'Reja tuzish',
    kinds: { title: 'Titul', columns: 'Ikki ustun', data: 'Ma’lumot', summary: 'Xulosa' },
  },
  outline: {
    title: 'Reja', making: 'Reja tuzilmoqda', makingX: 'Odatda 30 soniyadan oshmaydi.', hint: 'Slaydni bosib tahrirlang. Chapidan ushlab joyini almashtiring.',
    add: 'Slayd qo‘shish', again: 'Qayta tuzish', left: (n: number) => `Yana ${n} marta qayta tuzish mumkin`, ok: 'Rejani tasdiqlash',
    min: 'Kamida 5 ta slayd bo‘lishi kerak', max: 'Ko‘pi bilan 30 ta slayd bo‘ladi', removed: 'Slayd o‘chirildi', edit: 'tahrirlash', del: 'o‘chirish', move: 'surish',
    unnamed: 'Nomsiz slayd', failT: 'Reja tuzilmadi', failX: 'Xizmat javob bermadi. Ma’lumotingiz saqlangan.', limitT: 'Bugungi limit tugadi', limitX: 'Bir kunda 5 ta reja tuziladi. Ertaga davom eting.',
    name: 'Sarlavha', body: 'Mazmuni', bodyPh: 'Bu slaydda nima bo‘lishini qisqa yozing', saving: 'Saqlanmoqda', saved: 'Saqlandi', notSaved: 'Saqlanmadi. Internetni tekshiring.',
    refusedT: 'Bu mavzuga reja tuzib bo‘lmaydi', refusedX: 'Mavzuni o‘zgartirib ko‘ring.', change: 'Mavzuni o‘zgartirish', againT: 'Reja qayta tuzilsinmi?', againX: 'O‘zingiz kiritgan o‘zgarishlar o‘chadi.',
    pending: 'Sizda to‘lov kutayotgan 3 ta buyurtma bor. Avval ulardan birini yakunlang.', noWrite: 'Bot yoza olmaydi. Tayyor faylni ilovadan yuklab olasiz.',
  },
  pay: {
    title: 'To‘lov', order: (n: string) => `Buyurtma ${n}`, s1: 'Tayyor xabarni adminga yuboring', s2: 'Admin yuborgan kartaga pul o‘tkazing', s3: 'Chekni shu chatga tashlang',
    message: 'Yuboriladigan xabar', copy: 'Nusxalash', copied: 'Xabar nusxalandi', copyFail: 'Nusxalanmadi. Matnni belgilab oling.', write: 'Adminga yozish',
    note: 'Admin pul tushganini ko‘rgach ish boshlanadi. Fayl tayyor bo‘lmasa, pul 3 ish kunida to‘liq qaytadi.', noAdmin: 'Admin hali ulanmagan, xabarni nusxalab turing', fail: 'Chat ochilmasa, xabarni nusxalab shu manzilga yuboring:', hours: (a: string, b: string) => `Admin ${a} dan ${b} gacha javob beradi.`, backToPlan: 'Rejaga qaytish',
  },
  look1: {
    tag: 'Ko‘rish bepul', file: (p: string) => `fayl ${p}`, note: (p: string) => `Slaydlarni bepul tayyorlab ko‘rsatamiz. Yoqsa, faylni ${p} evaziga ochasiz.`,
    text: 'Slaydlar “Yopdim” belgisi bilan ko‘rinadi. Faylni ochsangiz, bu belgilar yo‘qoladi.', open: 'Faylni ochish', plan: 'Obunadan ochish', opens: 'Fayl ochiladi', gone: 'Ko‘rish muddati tugadi. Faylni ochsangiz, xuddi shu slaydlardan tayyorlanadi.',
    wait: 'Tayyor bo‘lgach bot xabar beradi, oynani yopsangiz bo‘ladi.', back: 'Slaydlarga qaytish', pay: 'Admin pul tushganini ko‘rgach fayl darrov ochiladi. Fayl ochilmasa, pul 3 ish kunida to‘liq qaytadi.', page: (n: number, of: number) => `${n}-slayd, jami ${of} ta`, err: 'Slaydlar ochilmadi',
  },
  status: {
    names: {
      draft: 'Qoralama', outline_ready: 'Reja tayyor', awaiting_payment: 'To‘lov kutilmoqda', queued: 'Navbatda', generating: 'Tayyorlanmoqda', done: 'Tayyor', failed: 'Tayyor bo‘lmadi', rejected: 'To‘lov rad etildi', expired: 'Muddati o‘tdi', refunded: 'Pul qaytarildi', cancelled: 'Bekor qilindi', review: 'Tekshiruvda', preview: 'Ko‘rishga tayyor',
    } as Record<Status, string>,
    text: {
      draft: '', outline_ready: '', awaiting_payment: 'Chekni yuborgan bo‘lsangiz, tasdiqni kuting.', queued: 'Tayyor bo‘lgach bot yuboradi, oynani yopsangiz bo‘ladi.', generating: 'Tayyor bo‘lgach bot yuboradi, oynani yopsangiz bo‘ladi.',
      done: 'Fakt va raqamlarni topshirishdan oldin tekshiring.', failed: 'Tayyorlashda xato bo‘ldi, pulingiz yo‘qolmaydi.', rejected: '',
      expired: '48 soat ichida to‘lov tasdiqlanmadi.', refunded: 'Pul kartangizga qaytarildi.', cancelled: 'Slaydlar qaytarildi.', review: '', preview: '',
    } as Record<Status, string>,
    freeFailed: 'Tayyorlashda xato bo‘ldi. Bepul qayta tayyorlashingiz mumkin.', again: 'Qayta tayyorlash',
    steps: { free: 'Bepul ko‘rish', made: 'Buyurtma berildi', check: 'To‘lov tekshirilmoqda', paid: 'To‘lov tasdiqlandi', bad: 'To‘lov rad etildi', late: 'To‘lov muddati o‘tdi', queue: 'Navbatda', text: 'Matn yozilmoqda', file: 'Fayl yig‘ilmoqda', broke: 'Tayyorlashda xato', ready: 'Tayyor' },
    download: 'Yuklab olish', repeat: 'Yana slayd tayyorlash', home: 'Bosh sahifaga qaytish', watermark: 'Oxirgi slaydda kichik “Yopdim” yozuvi bor.', resend: 'Qayta yuborish', proceed: 'To‘lovni davom ettirish', sent: 'Fayl bot chatingizga yuborildi. U shu yerda ham 30 kun turadi.', notSent: 'Bot sizga yoza olmadi, faylni shu yerdan yuklab oling. U 30 kun turadi.', gone: '30 kun o‘tgani uchun fayl o‘chirilgan.',
    look: 'Rasmda dizayn namunasi, sizning matningiz emas', missT: 'Buyurtma topilmadi',
    tConfirm: 'To‘lovni tasdiqlash', tReject: 'Rad etish', tAgain: 'Qayta ishga tushirish', tRefund: 'Pul qaytarildi', tNote: 'Test: admin o‘rniga siz bosasiz',
  },
  orders: { title: 'Buyurtmalarim', draft: 'Qoralama', active: 'Jarayonda', done: 'Tayyor', problem: 'Muammoli', emptyT: 'Hali buyurtma yo‘q', emptyX: 'Reja tuzish bepul, to‘lov undan keyin.', del: 'Qoralamani o‘chirish', delT: 'Qoralama o‘chirilsinmi?', delOk: 'O‘chirish', gone: 'Qoralama o‘chirildi', noneT: 'Bu yerda buyurtma yo‘q', errT: 'Buyurtmalar yuklanmadi' },
  work: {
    title: 'Kurs ishi', card: '10–80 bet, Word yoki PDF', s1: 'Mavzuni yozing', s2: 'Hajm va tarkib', s3: 'Titul varag‘i', s3x: 'Bir marta yozasiz, keyingisida o‘zi chiqadi.', lang: 'Ish qaysi tilda bo‘lsin?',
    what: 'Ish turi', kinds: { kurs: 'Kurs ishi', mustaqil: 'Mustaqil ish', loyiha: 'Loyiha ishi' }, subjectPh: 'Masalan, Bank ishi', topicPh: 'Kafedra bergan mavzuni aynan yozing', pages: 'Sahifalar soni', pagesX: (a: number, b: number) => `${a} dan ${b} gacha, istalgan son`, pagesErr: (a: number, b: number) => `${a} dan ${b} gacha son yozing`, word: 'Word', wordHint: 'tahrirlanadi',
    glossary: 'Glossariy', glossaryX: '15–20 ta atama izohi', appendix: 'Ilovada nima bo‘lsin?', appendixPh: 'Masalan, mijozlar uchun 10 savolli so‘rovnoma', appendixX: 'Bo‘sh qoldirsangiz, ilova bo‘limi umuman qo‘yilmaydi',
    sources: 'Manbalaringiz bormi?', sourcesPh: 'Har birini yangi qatordan yozing: muallif, nomi, yili', sourcesX: 'Bo‘sh qoldirsangiz, ilmiy bazadan o‘zimiz topib qo‘yamiz', extra: 'Kafedra talablari', extraPh: 'Masalan, 2-bobda bitta bank misolida tahlil bo‘lsin',
    toTitle: 'Titulga o‘tish', name: 'F.I.Sh.', namePh: 'Familiya Ism Sharif', university: 'Universitet yoki institut', universityPh: 'To‘liq nomi', faculty: 'Fakultet', department: 'Kafedra', direction: 'Yo‘nalish', course: 'Kurs', group: 'Guruh', lead: 'Ilmiy rahbar', leadHint: 'Bo‘sh qoldirsangiz, chiziq qo‘yiladi', city: 'Shahar', need: 'Bu maydonni to‘ldiring',
    note: 'Bu qoralama. Manbalar haqiqiy ilmiy bazadan olinadi, topshirishdan oldin ularni ko‘rib chiqing.', hint: 'Bob yoki bandni bosib tahrirlang. Bandlarni bob ichida surish mumkin.',
    generating: 'Boblar yozilmoqda, odatda 20 daqiqagacha. Tayyor bo‘lgach bot yuboradi.', done: 'Bu qoralama. O‘qib chiqing, manba va raqamlarni topshirishdan oldin tekshiring, o‘z tahlilingizni qo‘shing. OTMingizning AI haqidagi qoidasini ham bilib oling.', repeat: 'Yana kurs ishi',
    files: 'Materiallar', filesT: 'Kafedra talabi yoki materialingiz bormi?', filesX: 'Metodichka, korxona ma’lumoti yoki darslik betini yuklang. Matn shunga moslab yoziladi.', filesSkip: 'Materialsiz davom etish', fileAdd: 'Fayl yuklash',
    fileNote: 'Ko‘pi bilan 3 ta PDF yoki DOCX, har biri 10 MB gacha. Fayldagi matn AI’ga yuboriladi, shuning uchun shaxsiy ma’lumotli fayl yuklamang.', fileBad: '10 MB gacha PDF yoki DOCX yuklang', fileState: { pending: 'O‘qilmoqda', ready: 'O‘qildi', failed: 'Matn topilmadi, skan bo‘lsa kerak' },
    srcs: 'Manbalar', srcWait: 'Manbalar ilmiy bazadan qidirilmoqda, bir daqiqa kuting.', srcLater: 'Qidiruv cho‘zilib ketdi. Davom etsangiz bo‘ladi, manbalar yozish paytida topiladi.', srcCount: (n: number) => `${n} ta`, srcOpen: 'Ochib ko‘rish', srcUse: 'ishlatilsin',
    srcFew: (n: number) => `Bu mavzuda ${n} ta manba topildi, xolos. Mavzuni kengaytirsangiz yoki o‘z manbalaringizni qo‘shsangiz yaxshi bo‘ladi. Shundayicha ham davom etish mumkin.`,
    review: 'Ishni operator ko‘rib chiqmoqda. Keyin bot sizga yuboradi.', copy: 'Word nusxasi', check: 'Topshirishdan oldin', checkX: 'Quyidagilarni ko‘rib chiqing. Word faylda ular sariq rangda.', checkKind: { number: 'raqamni tekshiring', source: 'manba qo‘shing' }, checkNone: 'Alohida belgilangan joy yo‘q.', checkMore: (n: number) => `Yana ${n} ta joy faylda belgilangan`,
    re: (n: number) => `Bepul qayta yozdirish (${n})`, reT: 'Qaysi band qayta yozilsin?', reX: (n: number) => `7 kun ichida bepul, yana ${n} ta band`, reGo: 'Qayta yozish', reNone: 'Kamida bitta bandni tanlang', reWhat: 'Nimani o‘zgartiraylik?', rePh: 'Masalan, bitta bank misolida hisob-kitob qo‘shing', reLimit: 'Bepul qayta yozish tugagan yoki 7 kun o‘tgan.', tSend: 'Yuborish', tUnfit: 'Yaroqsiz',
  },
  plan: {
    title: 'Obuna', fill: 'Balansni to‘ldirish', cell: 'Obuna', cellX: 'Ko‘p slayd kerak bo‘lsa, arzonroq', off: 'Yo‘q', from: 'Obunadan', head: 'Bir oyga slayd oling', text: 'Har taqdimotga alohida to‘lamaysiz. Oxirgi slaydda “Yopdim” yozuvi bo‘lmaydi.',
    left: (n: number) => `${n} ta slayd`, rest: (n: number) => `${n} qoladi`, used: (a: number, b: number) => `${b} tadan ${a} tasi ishlatildi`, until: (d: string) => `${d} gacha`, reserved: (n: number) => `${n} tasi hozir tayyorlanayotgan buyurtmada`,
    home: (n: number, d: string) => `Obunada ${n} ta slayd bor, ${d} gacha`, next: (n: string, k: number) => `Keyingi davr: ${n}, ${k} ta slayd`, nextX: (d: string) => `${d} da o‘zi boshlanadi.`,
    start: 'Hozir boshlash', startT: 'Yangi davr hozir boshlansinmi?', startX: (n: number, d: string) => `Eski davrda ${n} ta slayd qolgan, u ${d} gacha edi. Hozir boshlasangiz, ular kuyadi.`,
    back: 'Pulni qaytarish', backT: 'Obuna bekor qilinsinmi?', backX: (n: string, x: string) => `${n} bekor bo‘ladi, ${x} balansingizga qaytadi.`, drop: 'So‘rovni bekor qilish',
    waiting: (n: string, x: string) => `${n}, ${x}: tasdiq kutmoqda`, waitingX: 'Admin pulni ko‘rgach, obuna o‘zi yoqiladi. So‘rov 48 soat turadi.', rejected: (x: string) => `Oxirgi so‘rov rad etildi: ${x}`,
    plans: 'Tariflar', renew: 'Keyingi davr', none: 'Hozir sotuvda tarif yo‘q', per: (n: number, d: number) => `${n} ta slayd, ${d} kun`, each: (x: string) => `1 slayd ${x}`, premium: 'Hamma dizayn ochiq', simple: 'Oddiy dizaynlar',
    compare: (a: string, b: string) => `Shuncha slayd alohida olinsa ${a}. Farqi ${b}.`, t0: (d: string) => `Hozirgi davringiz tugagach, ${d} da boshlanadi`, t1: (n: number) => `To‘lov tasdiqlangach ${n} kun amal qiladi`, t2: 'O‘zi uzaymaydi, kartadan pul yechilmaydi', t3: 'Ishlatilmagan slaydlar keyingi oyga o‘tmaydi', t4: 'Premium dizaynlar ham kiradi', t4no: 'Premium dizayn alohida to‘lanadi', t5: 'Birorta ham slayd ishlatmasangiz, 24 soat ichida pul balansga to‘liq qaytadi',
    work: 'Kurs ishi obunaga kirmaydi, u alohida to‘lanadi.', history: 'Sarf tarixi', kinds: { reserve: 'Taqdimot', release: 'Slaydlar qaytdi', return: 'Slaydlar qaytdi', grant: 'Qo‘shimcha slayd' }, remind: 'Eslatmalar', remindX: 'Limit va muddat haqida bot yozadi',
    whyLimit: (n: number) => `Obunada ${n} ta slayd qoldi, bu taqdimotga yetmaydi.`, cut: (n: number) => `${n} ta slaydni o‘chirsangiz, obunaga sig‘adi.`, whyTheme: 'Bu premium dizayn tarifingizga kirmaydi, shuning uchun taqdimot alohida to‘lanadi.',
    failed: 'Tayyorlashda xato bo‘ldi. Qayta boshlang, slayd ikkinchi marta yechilmaydi. 24 soatda hal bo‘lmasa, slaydlar o‘zi qaytadi.', tCancel: 'Slaydlarni qaytarish', queued: '3 ta buyurtmangiz tayyorlanmoqda. Biri tugashini kuting.', already: 'Keyingi davr allaqachon olingan.',
  },
  balance: {
    title: 'Balans', now: 'Hozir balansda', fill: 'To‘ldirish', amount: 'Qancha qo‘shasiz?', limits: (a: string, b: string) => `${a} dan ${b} gacha`, history: 'Tarix', empty: 'Bu yerda to‘ldirish va to‘lovlar tarixi chiqadi.',
    waiting: (x: string) => `${x} tasdiq kutmoqda`, waitingX: 'Admin pulni ko‘rgach, balansga o‘zi qo‘shiladi.', rejected: (x: string) => `Oxirgi so‘rov rad etildi: ${x}`,
    kinds: { topup: 'To‘ldirildi', order: 'Slayd uchun to‘landi', refund: 'Pul qaytdi', payout: 'Kartaga qaytarildi', plan: 'Obuna olindi' },
    pay: 'Balansdan to‘lash', short: (x: string) => `Yana ${x} kerak`, after: (x: string) => `To‘lovdan keyin ${x} qoladi`, ready: 'Balansingiz yetarli. To‘lashingiz bilan ish boshlanadi, adminga yozish shart emas.', low: 'Balansda pul yetarli emas', left: 'Balansda pul bor. Avval adminga yozib, uni qaytarib oling.', refunded: 'Pul balansingizga qaytarildi.',
  },
  settings: {
    title: 'Profil', guest: 'Mehmon', app: 'Ilova', help: 'Yordam', first: 'Birinchi taqdimot', used: 'Ishlatilgan', upTo: 'Ko‘rish bepul, 10 slaydgacha', price: '10 ta slayd', orders: 'Buyurtmalarim', admin: 'Adminga yozish', rules: 'Pul qaytarish', rulesX: 'Fayl texnik sabab bilan tayyor bo‘lmasa, pul 3 ish kunida to‘liq qaytadi. Buning uchun adminga buyurtma raqamini yozing.', hours: (a: string, b: string) => `${a}–${b}`, hello: 'Assalomu alaykum! Savolim bor.', lang: 'Ilova tili', theme: 'Ko‘rinish', auto: 'Avto', light: 'Yorug‘', dark: 'Tungi', wipe: 'Ma’lumotlarimni o‘chirish', wipeT: 'Hammasi o‘chirilsinmi?',
    wipeX: 'Buyurtmalaringiz va fayllaringiz butunlay o‘chadi. Buni qaytarib bo‘lmaydi.', busy: 'Buyurtmangiz tayyorlanmoqda. U tugagach o‘chirsangiz bo‘ladi.', wipeOk: 'Butunlay o‘chirish', wiped: 'Ma’lumotlar o‘chirildi',
  },
  thesis: { title: 'BMI bo‘yicha so‘rov', message: (x: string) => `Assalomu alaykum! BMI (diplom ishi) bo‘yicha yozyapman.\nMavzu: ${x}`, text: 'Mavzuni yozing. Muddat va narxni admin siz bilan kelishadi.', topicPh: 'Masalan, Tijorat banklarida risklarni boshqarish' },
  errT: 'Ma’lumot yuklanmadi', errX: 'Internetni tekshirib, qayta urinib ko‘ring.', authT: 'Kirish muddati tugagan', authX: 'Ilovani yopib, Telegram botidan qayta oching.', blockedT: 'Hisobingiz bloklangan', blockedX: 'Savolingiz bo‘lsa, adminga yozing.', slow: 'So‘rovlar ko‘payib ketdi. Bir daqiqa kuting.',
  deckLang: { 'uz-Latn': ['O‘zbekcha', 'lotin'], 'uz-Cyrl': ['Ўзбекча', 'kirill'], ru: ['Русский', 'rus'], en: ['English', 'ingliz'] } as Record<DeckLang, [string, string]>,
  family: { akademik: 'Akademik', minimal: 'Minimal', tech: 'Tech', tabiat: 'Tabiat', tarixiy: 'Tarixiy', ijodiy: 'Ijodiy' } as Record<Family, string>,
  look: { tabiat_01: ['Barg', 'Barg shakllari, iliq va yashil ranglar'], akademik_01: ['Klassik', 'Serif sarlavha, ingichka chiziqlar, oq fon'], minimal_01: ['Sokin', 'Yirik shrift, ko‘p bo‘sh joy, bitta rang'], tech_01: ['Kod', 'To‘q fon, to‘r chiziqlar, kod shrifti'], tarixiy_01: ['Girih', 'Qog‘oz tusi, girih naqshi, peshtoq'], ijodiy_01: ['Blok', 'Yorqin bloklar, katta raqamlar'], tabiat_02: ['Tog‘lar', 'Tog‘ manzarasi, sokin yashil'], tabiat_03: ['To‘lqin', 'Dengiz to‘lqinlari, ko‘k tuslar'], tabiat_04: ['Novda', 'To‘q yashil fon, barg novdalari'], tabiat_05: ['Hujayra', 'Hujayra doiralari, qizil va moviy'], akademik_02: ['Ustunlar', 'Ustunli bino, to‘q ko‘k'], akademik_03: ['Kutubxona', 'Kitob javoni, to‘q qizil'], akademik_04: ['Daftar', 'Chiziqli daftar varag‘i, ko‘k siyoh'], akademik_05: ['O‘sish', 'O‘suvchi ustunlar, yashil'], minimal_02: ['Halqa', 'Ingichka halqalar, och ko‘k'], minimal_03: ['Tun', 'Qora fon, sariq yarim oy'], minimal_04: ['Nafas', 'Oq fon, bitta yumshoq yashil shakl'], minimal_05: ['Ramka', 'Ingichka ramka, markazda matn'], tech_02: ['Plata', 'Elektron plata chiziqlari, oq fon'], tech_03: ['Panjara', 'Olti burchaklar, to‘q ko‘k va to‘q sariq'], tech_04: ['Signal', 'To‘lqin grafigi, to‘q fon'], tech_05: ['Chizma', 'Muhandislik chizmasi, ko‘k qog‘oz'], tarixiy_02: ['Adras', 'Adras naqshi, qizil va tilla rang'], tarixiy_03: ['Koshin', 'Yulduzli koshin, feruza'], tarixiy_04: ['Qo‘lyozma', 'Eski varaq, gajakli hoshiya'], tarixiy_05: ['Ravoq', 'Ravoqlar qatori, g‘isht rangi'], ijodiy_02: ['Shakllar', 'Rangli geometrik shakllar'], ijodiy_03: ['Tezlik', 'Qiya chiziqlar, pushti va sariq'], ijodiy_04: ['Suhbat', 'Suhbat pufakchalari, ko‘k'], ijodiy_05: ['Nuqtalar', 'Gazeta nuqtalari, to‘q sariq'], tabiat_06: ['Shafaq', 'To‘q osmon, tong yorug‘i'], akademik_06: ['Gazeta', 'Ulkan sarlavha, qora va qizil'], minimal_06: ['Qum', 'Yumshoq shakllar, qum ranglari'], tech_06: ['Metro', 'Metro yo‘llari va bekatlar'], tarixiy_06: ['Anor', 'Qizil anor, to‘q ko‘k barglar'], ijodiy_06: ['Kulgich', 'Quyosh, bulut va qalam, quvnoq'], tabiat_07: ['Ko‘l', 'Surat: tog‘ ko‘li va bulutlar'], akademik_07: ['Fasad', 'Surat: zamonaviy bino devori'], minimal_07: ['Oqshom', 'Surat: tuman ichidagi tog‘lar'], tech_07: ['Koinot', 'Surat: Heliks tumanligi, qora fon'], tarixiy_07: ['Xiva', 'Surat: Islomxo‘ja madrasasi peshtog‘i'], ijodiy_07: ['Qalamlar', 'Surat: rangli qalamlar, pushti fon'] } as Record<string, [string, string]>,
  fits: { akademik: 'Huquq, pedagogika, iqtisod', minimal: 'Menejment, psixologiya', tech: 'Dasturlash, matematika, fizika', tabiat: 'Biologiya, tibbiyot, ekologiya', tarixiy: 'Tarix, adabiyot, san’at', ijodiy: 'Marketing, dizayn, chet tili' } as Record<Family, string>,
  locale: 'uz-Latn-UZ',
}
type Dict = typeof uz

const ru: Dict = {
  back: 'Назад', close: 'Закрыть', next: 'Продолжить', retry: 'Повторить', cancel: 'Отмена', undo: 'Вернуть', all: 'Все',
  sum: 'сум', free: 'Бесплатно', optional: 'необязательно', testMode: 'Тестовый режим',
  slides: (n) => ruCount(n, 'слайд', 'слайда', 'слайдов'),
  pages: (n) => `${n} стр.`,
  tabs: { home: 'Главная', make: 'Создать', orders: 'Заказы', settings: 'Профиль' },
  welcome: { title: 'Тема ваша, слайды наши', text: 'План, текст и дизайн в одном месте. Файл PowerPoint можно редактировать самому.', start: 'Начать', lang: 'Язык приложения' },
  home: {
    title: 'Закажите слайды за 2 минуты', text: 'Напишите тему, выберите дизайн, утвердите план.', order: 'Создать слайды',
    priceNote: (p) => `10 слайдов ${p}`, freeNote: 'Первую посмотрите бесплатно, до 10 слайдов', other: 'Другие работы', busy: (n) => `${ruCount(n, 'заказ', 'заказа', 'заказов')} в работе`, calm: 'Тема ваша, слайды наши', what: 'Что подготовить?', slidesX: '5–30 слайдов, PowerPoint или PDF',
    designs: 'Дизайны', recent: 'Последние заказы', thesis: 'ВКР (дипломная работа)', thesisText: 'Условия обсуждаются с админом',
    empty: 'Заказов пока нет. Первый появится здесь.',
  },
  form: {
    title: 'Новые слайды', s1: 'Напишите тему', s2: 'Объём и файл', lang: 'На каком языке слайды?', subject: 'Предмет', subjectPh: 'Например, Биология',
    topic: 'Тема', topicPh: 'Например, Этапы фотосинтеза', topicHint: 'Чем точнее тема, тем лучше план', count: 'Количество слайдов', withTitle: 'с титульным',
    less: 'Убрать один', more: 'Добавить один', file: 'Тип файла', pptx: 'PowerPoint', pptxHint: 'можно менять', pdf: 'PDF', pdfHint: 'для печати',
    recent: 'Последние предметы', extra: 'Дополнительно', extraPh: 'Например, нужны 3 таблицы', toDesign: 'Выбрать дизайн', errSubject: 'Введите предмет', errTopic: 'Напишите тему подробнее',
  },
  design: {
    title: 'Выбор дизайна', fit: (s) => `Подходит: ${s}`, every: 'Все дизайны', premium: 'Премиум', simple: 'Обычный', pick: 'Выбрать этот дизайн',
    subjects: 'Для предметов', emptyT: 'Здесь пока нет дизайнов', emptyX: 'Выберите другую группу.', errT: 'Дизайны не загрузились', makeOutline: 'Составить план',
    kinds: { title: 'Титул', columns: 'Колонки', data: 'Данные', summary: 'Выводы' },
  },
  outline: {
    title: 'План', making: 'Составляем план', makingX: 'Обычно это занимает до 30 секунд.', hint: 'Нажмите на слайд, чтобы изменить. Потяните слева, чтобы переставить.',
    add: 'Добавить слайд', again: 'Составить заново', left: (n) => `Можно составить заново ещё ${ruCount(n, 'раз', 'раза', 'раз')}`, ok: 'Утвердить план',
    min: 'Нужно не меньше 5 слайдов', max: 'Не больше 30 слайдов', removed: 'Слайд удалён', edit: 'изменить', del: 'удалить', move: 'переместить',
    unnamed: 'Без названия', failT: 'План не составлен', failX: 'Сервис не ответил. Ваши данные сохранены.', limitT: 'Лимит на сегодня исчерпан', limitX: 'В день можно составить 5 планов. Продолжите завтра.',
    name: 'Заголовок', body: 'Содержание', bodyPh: 'Кратко напишите, что будет на этом слайде', saving: 'Сохраняем', saved: 'Сохранено', notSaved: 'Не сохранено. Проверьте интернет.',
    refusedT: 'По этой теме план составить нельзя', refusedX: 'Попробуйте изменить тему.', change: 'Изменить тему', againT: 'Составить план заново?', againX: 'Ваши изменения будут удалены.',
    pending: 'У вас уже 3 заказа ждут оплаты. Сначала завершите один из них.', noWrite: 'Бот не сможет написать вам. Готовый файл скачаете в приложении.',
  },
  pay: {
    title: 'Оплата', order: (n) => `Заказ ${n}`, s1: 'Отправьте админу готовое сообщение', s2: 'Переведите деньги на карту, которую пришлёт админ', s3: 'Отправьте чек в тот же чат',
    message: 'Сообщение для админа', copy: 'Копировать', copied: 'Сообщение скопировано', copyFail: 'Не удалось скопировать. Выделите текст вручную.', write: 'Написать админу',
    note: 'Работа начнётся, когда админ увидит оплату. Если файл не получится, деньги вернутся полностью за 3 рабочих дня.', noAdmin: 'Админ ещё не подключён, пока скопируйте сообщение', fail: 'Если чат не открылся, скопируйте сообщение и отправьте сюда:', hours: (a, b) => `Админ отвечает с ${a} до ${b}.`, backToPlan: 'Вернуться к плану',
  },
  look1: {
    tag: 'Просмотр бесплатно', file: (p) => `файл ${p}`, note: (p) => `Слайды подготовим и покажем бесплатно. Если понравятся, откроете файл за ${p}.`,
    text: 'Слайды показаны с надписью «Yopdim». Когда откроете файл, этих надписей не будет.', open: 'Открыть файл', plan: 'Открыть по подписке', opens: 'Файл откроется', gone: 'Срок просмотра закончился. Если откроете файл, соберём его из тех же слайдов.',
    wait: 'Бот сообщит, когда всё будет готово, окно можно закрыть.', back: 'Вернуться к слайдам', pay: 'Файл откроется сразу, когда админ увидит оплату. Если этого не случится, деньги вернутся полностью за 3 рабочих дня.', page: (n, of) => `Слайд ${n} из ${of}`, err: 'Слайды не открылись',
  },
  status: {
    names: { draft: 'Черновик', outline_ready: 'План готов', awaiting_payment: 'Ожидает оплаты', queued: 'В очереди', generating: 'Готовится', done: 'Готово', failed: 'Не получилось', rejected: 'Оплата отклонена', expired: 'Срок истёк', refunded: 'Деньги возвращены', cancelled: 'Отменён', review: 'На проверке', preview: 'Можно смотреть' },
    text: {
      draft: '', outline_ready: '', awaiting_payment: 'Если чек отправлен, дождитесь подтверждения.', queued: 'Бот пришлёт готовый файл, окно можно закрыть.', generating: 'Бот пришлёт готовый файл, окно можно закрыть.',
      done: 'Проверьте факты и цифры перед сдачей.', failed: 'При подготовке произошла ошибка, деньги не пропадут.', rejected: '',
      expired: 'Оплата не подтверждена за 48 часов.', refunded: 'Деньги возвращены на вашу карту.', cancelled: 'Слайды возвращены.', review: '', preview: '',
    },
    freeFailed: 'При подготовке произошла ошибка. Можно бесплатно повторить.', again: 'Создать заново',
    steps: { free: 'Бесплатный просмотр', made: 'Заказ создан', check: 'Оплата проверяется', paid: 'Оплата подтверждена', bad: 'Оплата отклонена', late: 'Срок оплаты истёк', queue: 'В очереди', text: 'Пишем текст', file: 'Собираем файл', broke: 'Ошибка при создании', ready: 'Готово' },
    download: 'Скачать', repeat: 'Создать ещё слайды', home: 'На главную', watermark: 'На последнем слайде есть небольшая надпись «Yopdim».', resend: 'Отправить снова', proceed: 'Продолжить оплату', sent: 'Файл отправлен в чат с ботом. Здесь он тоже хранится 30 дней.', notSent: 'Бот не смог вам написать, скачайте файл здесь. Он хранится 30 дней.', gone: 'Прошло 30 дней, файл удалён.',
    look: 'На картинке образец дизайна, не ваш текст', missT: 'Заказ не найден',
    tConfirm: 'Подтвердить оплату', tReject: 'Отклонить', tAgain: 'Запустить заново', tRefund: 'Деньги возвращены', tNote: 'Тест: вы нажимаете вместо админа',
  },
  orders: { title: 'Мои заказы', draft: 'Черновики', active: 'В работе', done: 'Готовые', problem: 'С проблемой', emptyT: 'Заказов пока нет', emptyX: 'План бесплатный, оплата после него.', del: 'Удалить черновик', delT: 'Удалить черновик?', delOk: 'Удалить', gone: 'Черновик удалён', noneT: 'Здесь пока пусто', errT: 'Заказы не загрузились' },
  work: {
    title: 'Курсовая работа', card: '10–80 страниц, Word или PDF', s1: 'Напишите тему', s2: 'Объём и состав', s3: 'Титульный лист', s3x: 'Заполните один раз, дальше всё появится само.', lang: 'На каком языке работа?',
    what: 'Вид работы', kinds: { kurs: 'Курсовая', mustaqil: 'Самостоятельная', loyiha: 'Проектная' }, subjectPh: 'Например, Банковское дело', topicPh: 'Напишите тему точно, как дала кафедра', pages: 'Количество страниц', pagesX: (a, b) => `От ${a} до ${b}, любое число`, pagesErr: (a, b) => `Введите число от ${a} до ${b}`, word: 'Word', wordHint: 'можно менять',
    glossary: 'Глоссарий', glossaryX: 'Пояснения к 15–20 терминам', appendix: 'Что должно быть в приложении?', appendixPh: 'Например, анкета для клиентов из 10 вопросов', appendixX: 'Если оставить пустым, раздела с приложениями не будет',
    sources: 'Есть свои источники?', sourcesPh: 'Каждый с новой строки: автор, название, год', sourcesX: 'Если оставить пустым, сами подберём из научной базы', extra: 'Требования кафедры', extraPh: 'Например, во 2-й главе анализ на примере одного банка',
    toTitle: 'К титульному листу', name: 'Ф.И.О.', namePh: 'Фамилия Имя Отчество', university: 'Университет или институт', universityPh: 'Полное название', faculty: 'Факультет', department: 'Кафедра', direction: 'Направление', course: 'Курс', group: 'Группа', lead: 'Научный руководитель', leadHint: 'Если оставить пустым, будет линия', city: 'Город', need: 'Заполните это поле',
    note: 'Это черновик. Источники берутся из настоящей научной базы, просмотрите их перед сдачей.', hint: 'Нажмите на главу или пункт, чтобы изменить. Пункты можно переставлять внутри главы.',
    generating: 'Главы пишутся, обычно до 20 минут. Готовый файл пришлёт бот.', done: 'Это черновик. Прочитайте его, проверьте источники и цифры, добавьте свой анализ. Узнайте и правила вашего вуза об ИИ.', repeat: 'Ещё одна работа',
    files: 'Материалы', filesT: 'Есть требования кафедры или свои материалы?', filesX: 'Загрузите методичку, данные предприятия или страницы учебника. Текст будет написан с их учётом.', filesSkip: 'Продолжить без материалов', fileAdd: 'Загрузить файл',
    fileNote: 'До 3 файлов PDF или DOCX, каждый до 10 МБ. Текст из файла отправляется ИИ, поэтому не загружайте файлы с личными данными.', fileBad: 'Загрузите PDF или DOCX до 10 МБ', fileState: { pending: 'Читаем', ready: 'Прочитан', failed: 'Текст не найден, возможно, это скан' },
    srcs: 'Источники', srcWait: 'Ищем источники в научной базе, подождите минуту.', srcLater: 'Поиск затянулся. Можно продолжить, источники найдутся во время написания.', srcCount: (n) => String(n), srcOpen: 'Открыть', srcUse: 'использовать',
    srcFew: (n) => `По этой теме нашлось источников: ${n}. Лучше расширить тему или добавить свои источники. Продолжить можно и так.`,
    review: 'Работу просматривает оператор. Затем бот пришлёт её вам.', copy: 'Копия в Word', check: 'Перед сдачей', checkX: 'Просмотрите эти места. В файле Word они выделены жёлтым.', checkKind: { number: 'проверьте цифру', source: 'добавьте источник' }, checkNone: 'Особо отмеченных мест нет.', checkMore: (n) => `Ещё отмечено в файле: ${n}`,
    re: (n) => `Переписать бесплатно (${n})`, reT: 'Какой пункт переписать?', reX: (n) => `Бесплатно в течение 7 дней, осталось пунктов: ${n}`, reGo: 'Переписать', reNone: 'Выберите хотя бы один пункт', reWhat: 'Что изменить?', rePh: 'Например, добавьте расчёт на примере одного банка', reLimit: 'Бесплатные исправления закончились, или прошло 7 дней.', tSend: 'Отправить', tUnfit: 'Не годится',
  },
  plan: {
    title: 'Подписка', fill: 'Пополнить баланс', cell: 'Подписка', cellX: 'Выгоднее, если нужно много слайдов', off: 'Нет', from: 'Из подписки', head: 'Слайды на месяц', text: 'Не нужно платить за каждую презентацию. На последнем слайде не будет надписи «Yopdim».',
    left: (n) => ruCount(n, 'слайд', 'слайда', 'слайдов'), rest: (n) => `останется ${n}`, used: (a, b) => `Использовано ${a} из ${b}`, until: (d) => `до ${d}`, reserved: (n) => `${n} сейчас в заказе, который готовится`,
    home: (n, d) => `В подписке ${ruCount(n, 'слайд', 'слайда', 'слайдов')}, до ${d}`, next: (n, k) => `Следующий период: ${n}, ${ruCount(k, 'слайд', 'слайда', 'слайдов')}`, nextX: (d) => `Начнётся сам ${d}.`,
    start: 'Начать сейчас', startT: 'Начать новый период сейчас?', startX: (n, d) => `В старом периоде осталось слайдов: ${n}, он действовал до ${d}. Если начать сейчас, они сгорят.`,
    back: 'Вернуть деньги', backT: 'Отменить подписку?', backX: (n, x) => `${n} будет отменена, ${x} вернутся на баланс.`, drop: 'Отменить запрос',
    waiting: (n, x) => `${n}, ${x}: ждёт подтверждения`, waitingX: 'Когда админ увидит деньги, подписка включится сама. Запрос действует 48 часов.', rejected: (x) => `Последний запрос отклонён: ${x}`,
    plans: 'Тарифы', renew: 'Следующий период', none: 'Сейчас тарифов нет', per: (n, d) => `${ruCount(n, 'слайд', 'слайда', 'слайдов')}, ${ruCount(d, 'день', 'дня', 'дней')}`, each: (x) => `1 слайд ${x}`, premium: 'Открыты все дизайны', simple: 'Обычные дизайны',
    compare: (a, b) => `По отдельности столько слайдов стоит ${a}. Разница ${b}.`, t0: (d) => `Начнётся ${d}, когда закончится текущий период`, t1: (n) => `Действует ${ruCount(n, 'день', 'дня', 'дней')} после подтверждения`, t2: 'Сама не продлевается, с карты ничего не списывается', t3: 'Неиспользованные слайды не переходят на следующий месяц', t4: 'Премиум-дизайны входят', t4no: 'Премиум-дизайн оплачивается отдельно', t5: 'Если не использовать ни одного слайда, за 24 часа деньги полностью вернутся на баланс',
    work: 'Курсовая не входит в подписку, она оплачивается отдельно.', history: 'История', kinds: { reserve: 'Презентация', release: 'Слайды вернулись', return: 'Слайды вернулись', grant: 'Дополнительные слайды' }, remind: 'Напоминания', remindX: 'Бот напишет об остатке и сроке',
    whyLimit: (n) => `В подписке осталось слайдов: ${n}. На эту презентацию не хватает.`, cut: (n) => `Удалите слайдов: ${n}, и она поместится.`, whyTheme: 'Этот премиум-дизайн не входит в ваш тариф, поэтому презентация оплачивается отдельно.',
    failed: 'При подготовке произошла ошибка. Запустите заново, слайды второй раз не спишутся. Если за 24 часа не получится, они вернутся сами.', tCancel: 'Вернуть слайды', queued: 'Уже готовятся 3 заказа. Дождитесь одного из них.', already: 'Следующий период уже куплен.',
  },
  balance: {
    title: 'Баланс', now: 'Сейчас на балансе', fill: 'Пополнить', amount: 'Сколько добавить?', limits: (a, b) => `От ${a} до ${b}`, history: 'История', empty: 'Здесь появится история пополнений и оплат.',
    waiting: (x) => `${x}: ждёт подтверждения`, waitingX: 'Когда админ увидит деньги, они сами появятся на балансе.', rejected: (x) => `Последний запрос отклонён: ${x}`,
    kinds: { topup: 'Пополнение', order: 'Оплата слайдов', refund: 'Возврат', payout: 'Возврат на карту', plan: 'Подписка' },
    pay: 'Оплатить с баланса', short: (x) => `Не хватает ${x}`, after: (x) => `После оплаты останется ${x}`, ready: 'Денег на балансе достаточно. Работа начнётся сразу после оплаты, писать админу не нужно.', low: 'На балансе недостаточно денег', left: 'На балансе есть деньги. Сначала верните их через админа.', refunded: 'Деньги возвращены на ваш баланс.',
  },
  settings: {
    title: 'Профиль', guest: 'Гость', app: 'Приложение', help: 'Помощь', first: 'Первая презентация', used: 'Использована', upTo: 'Просмотр бесплатно, до 10 слайдов', price: '10 слайдов', orders: 'Мои заказы', admin: 'Написать админу', rules: 'Возврат денег', rulesX: 'Если файл не получится по технической причине, деньги вернутся полностью за 3 рабочих дня. Для этого напишите админу номер заказа.', hours: (a, b) => `${a}–${b}`, hello: 'Здравствуйте! У меня вопрос.', lang: 'Язык приложения', theme: 'Оформление', auto: 'Авто', light: 'Светлое', dark: 'Тёмное', wipe: 'Удалить мои данные', wipeT: 'Удалить всё?',
    wipeX: 'Ваши заказы и файлы будут удалены навсегда. Это нельзя отменить.', busy: 'Ваш заказ готовится. Удалить можно после завершения.', wipeOk: 'Удалить навсегда', wiped: 'Данные удалены',
  },
  thesis: { title: 'Запрос по ВКР', message: (x) => `Здравствуйте! Пишу по поводу ВКР (дипломной работы).\nТема: ${x}`, text: 'Напишите тему. Срок и цену админ обсудит с вами.', topicPh: 'Например, Управление рисками в коммерческих банках' },
  errT: 'Данные не загрузились', errX: 'Проверьте интернет и попробуйте ещё раз.', authT: 'Время входа истекло', authX: 'Закройте приложение и откройте его снова из бота.', blockedT: 'Ваш аккаунт заблокирован', blockedX: 'Если есть вопросы, напишите админу.', slow: 'Слишком много запросов. Подождите минуту.',
  deckLang: { 'uz-Latn': ['O‘zbekcha', 'латиница'], 'uz-Cyrl': ['Ўзбекча', 'кириллица'], ru: ['Русский', 'русский'], en: ['English', 'английский'] },
  family: { akademik: 'Академичный', minimal: 'Минимализм', tech: 'Технологии', tabiat: 'Природа', tarixiy: 'История', ijodiy: 'Креатив' },
  look: { tabiat_01: ['Лист', 'Формы листьев, тёплые и зелёные цвета'], akademik_01: ['Классика', 'Шрифт с засечками, тонкие линии, белый фон'], minimal_01: ['Покой', 'Крупный шрифт, много воздуха, один цвет'], tech_01: ['Код', 'Тёмный фон, сетка, шрифт кода'], tarixiy_01: ['Гирих', 'Тон бумаги, узор гирих, арка'], ijodiy_01: ['Блок', 'Яркие блоки, крупные цифры'], tabiat_02: ['Горы', 'Горный пейзаж, спокойный зелёный'], tabiat_03: ['Волна', 'Морские волны, синие тона'], tabiat_04: ['Ветвь', 'Тёмно-зелёный фон, ветви'], tabiat_05: ['Клетка', 'Круги клеток, красный и бирюзовый'], akademik_02: ['Колонны', 'Здание с колоннами, тёмно-синий'], akademik_03: ['Библиотека', 'Книжная полка, бордовый'], akademik_04: ['Тетрадь', 'Лист в линейку, синие чернила'], akademik_05: ['Рост', 'Растущие столбцы, зелёный'], minimal_02: ['Кольцо', 'Тонкие кольца, светло-синий'], minimal_03: ['Ночь', 'Чёрный фон, жёлтый полумесяц'], minimal_04: ['Дыхание', 'Белый фон, одна мягкая зелёная форма'], minimal_05: ['Рамка', 'Тонкая рамка, текст по центру'], tech_02: ['Плата', 'Дорожки платы, белый фон'], tech_03: ['Соты', 'Шестиугольники, тёмно-синий и оранжевый'], tech_04: ['Сигнал', 'График волны, тёмный фон'], tech_05: ['Чертёж', 'Инженерный чертёж, синяя бумага'], tarixiy_02: ['Адрас', 'Узор адрас, красный и золотой'], tarixiy_03: ['Изразцы', 'Звёздчатая плитка, бирюза'], tarixiy_04: ['Рукопись', 'Старый лист, узорная кайма'], tarixiy_05: ['Арки', 'Ряд арок, кирпичный цвет'], ijodiy_02: ['Фигуры', 'Цветная геометрия'], ijodiy_03: ['Скорость', 'Косые полосы, розовый и жёлтый'], ijodiy_04: ['Диалог', 'Облачка диалога, синий'], ijodiy_05: ['Точки', 'Газетный растр, оранжевый'], tabiat_06: ['Заря', 'Тёмное небо, свет рассвета'], akademik_06: ['Газета', 'Огромный заголовок, чёрный и красный'], minimal_06: ['Песок', 'Мягкие формы, песочные цвета'], tech_06: ['Метро', 'Линии метро и станции'], tarixiy_06: ['Гранат', 'Красный гранат, тёмно-синие листья'], ijodiy_06: ['Улыбка', 'Солнце, облако и карандаш'], tabiat_07: ['Озеро', 'Фото: горное озеро и облака'], akademik_07: ['Фасад', 'Фото: стена современного здания'], minimal_07: ['Сумерки', 'Фото: горы в тумане'], tech_07: ['Космос', 'Фото: туманность Улитка, чёрный фон'], tarixiy_07: ['Хива', 'Фото: портал медресе Ислам-ходжи'], ijodiy_07: ['Карандаши', 'Фото: цветные карандаши на розовом'] },
  fits: { akademik: 'Право, педагогика, экономика', minimal: 'Менеджмент, психология', tech: 'Программирование, математика, физика', tabiat: 'Биология, медицина, экология', tarixiy: 'История, литература, искусство', ijodiy: 'Маркетинг, дизайн, языки' },
  locale: 'ru-RU',
}

/** The Cyrillic texts are made from the Latin ones, so the two can never drift apart. */
const cyrl: Dict = { ...cyrillicDict(uz), deckLang: { 'uz-Latn': ['O‘zbekcha', 'лотин'], 'uz-Cyrl': ['Ўзбекча', 'кирилл'], ru: ['Русский', 'рус'], en: ['English', 'инглиз'] }, locale: 'uz-Cyrl-UZ' }

export const dict: Record<AppLang, Dict> = { uz, 'uz-Cyrl': cyrl, ru }
export const APP_LANGS: [AppLang, string][] = [['uz', 'O‘zbek'], ['uz-Cyrl', 'Ўзбек'], ['ru', 'Русский']]
export type T = Dict
export const date = (iso: string) => { const d = new Date(iso); return `${String(d.getDate()).padStart(2, '0')}.${String(d.getMonth() + 1).padStart(2, '0')}.${d.getFullYear()}` }
export const sum = (n: number, t: T) => `${String(n).replace(/\B(?=(\d{3})+$)/g, '\u00a0')}\u00a0${t.sum}`
/** A price: nothing to pay reads as "free". */
export const money = (n: number, t: T) => (n === 0 ? t.free : sum(n, t))
