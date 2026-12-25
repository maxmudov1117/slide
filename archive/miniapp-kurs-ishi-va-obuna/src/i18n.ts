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
  tabs: { home: 'Bosh sahifa', orders: 'Buyurtmalar', plan: 'Obuna', settings: 'Sozlamalar' },
  welcome: { title: 'Mavzu sizdan, slayd bizdan', text: 'Reja, matn va dizayn bir joyda. PowerPoint faylini o‘zingiz ham tahrirlaysiz.', start: 'Boshlash', lang: 'Ilova tili' },
  home: {
    title: 'Slaydni 2 daqiqada buyurtma qiling', text: 'Mavzuni yozing, dizayn tanlang, rejani tasdiqlang.', order: 'Slayd tayyorlash',
    freeNote: 'Birinchi taqdimot bepul, 10 slaydgacha', priceNote: (p: string) => `Har slayd ${p}`, subNote: (n: number) => `Obunangizda ${n} slayd bor`,
    designs: 'Dizaynlar', recent: 'Oxirgi buyurtmalar', thesis: 'BMI (diplom ishi)', thesisText: 'Shartlari admin bilan kelishiladi',
    empty: 'Hali buyurtma yo‘q. Birinchisi shu yerda chiqadi.',
  },
  form: {
    title: 'Yangi slayd', s1: 'Mavzuni yozing', s2: 'Hajm va fayl', lang: 'Slayd qaysi tilda bo‘lsin?', subject: 'Fan', subjectPh: 'Masalan, Biologiya',
    topic: 'Mavzu', topicPh: 'Masalan, Fotosintez bosqichlari', topicHint: 'Aniq mavzu yaxshiroq reja beradi', count: 'Slaydlar soni', withTitle: 'titul bilan',
    less: 'Bitta kamaytirish', more: 'Bitta ko‘paytirish', file: 'Fayl turi', pptx: 'PowerPoint', pptxHint: 'tahrirlanadi', pdf: 'PDF', pdfHint: 'chop etishga',
    extra: 'Qo‘shimcha talab', extraPh: 'Masalan, 3 ta jadval bo‘lsin', toDesign: 'Dizayn tanlash', errSubject: 'Fan nomini yozing', errTopic: 'Mavzu kamida 5 ta belgi bo‘lsin',
  },
  design: {
    title: 'Dizayn tanlash', fit: (s: string) => `${s} uchun mos`, every: 'Barcha dizaynlar', premium: 'Premium', simple: 'Oddiy', pick: 'Shu dizaynni tanlash',
    subjects: 'Mos fanlar', emptyT: 'Bu oilada dizayn yo‘q', emptyX: 'Boshqa oilani tanlang.', errT: 'Dizaynlar yuklanmadi', makeOutline: 'Reja tuzish',
    notFree: 'Premium dizayn bepul taqdimotga kirmaydi.',
    kinds: { title: 'Titul', columns: 'Ikki ustun', data: 'Ma’lumot', summary: 'Xulosa' },
  },
  outline: {
    title: 'Reja', making: 'Reja tuzilmoqda', makingX: 'Odatda 30 soniyadan oshmaydi.', hint: 'Bandni bosib tahrirlang. Chapidan ushlab joyini almashtiring.',
    add: 'Band qo‘shish', again: 'Qayta tuzish', left: (n: number) => `Bugun yana ${n} marta qayta tuzish mumkin`, ok: 'Rejani tasdiqlash',
    min: 'Kamida 5 ta slayd bo‘lishi kerak', max: 'Ko‘pi bilan 30 ta slayd bo‘ladi', removed: 'Band o‘chirildi', edit: 'tahrirlash', del: 'o‘chirish', move: 'surish',
    unnamed: 'Nomsiz band', failT: 'Reja tuzilmadi', failX: 'Xizmat javob bermadi. Ma’lumotingiz saqlangan.', limitT: 'Bugungi limit tugadi', limitX: 'Bir kunda 5 ta reja tuziladi. Ertaga davom eting.',
  },
  pay: {
    title: 'To‘lov', order: (n: string) => `Buyurtma ${n}`, s1: 'Tayyor xabarni adminga yuboring', s2: 'Admin yuborgan kartaga pul o‘tkazing', s3: 'Chekni shu chatga tashlang',
    message: 'Yuboriladigan xabar', copy: 'Nusxalash', copied: 'Xabar nusxalandi', copyFail: 'Nusxalanmadi. Matnni belgilab oling.', write: 'Adminga yozish',
    note: 'Admin pul tushganini ko‘rgach ish boshlanadi. Fayl tayyor bo‘lmasa, pul 3 ish kunida to‘liq qaytadi.', noAdmin: 'Test rejimi: bu yerda admin chati ochiladi',
  },
  status: {
    names: {
      awaiting_payment: 'To‘lov kutilmoqda', queued: 'Navbatda', generating: 'Tayyorlanmoqda', done: 'Tayyor', failed: 'Tayyor bo‘lmadi', rejected: 'To‘lov rad etildi', expired: 'Muddati tugadi', refunded: 'Pul qaytarildi',
    } as Record<Status, string>,
    text: {
      awaiting_payment: 'Admin pul tushganini tekshirgach, buyurtma navbatga tushadi.', queued: 'Ilovani yopsangiz ham bo‘ladi. Fayl tayyor bo‘lsa, bot yozadi.', generating: 'Matn va dizayn joylanmoqda. Odatda 3 daqiqagacha.',
      done: 'Fayl bot chatingizga ham yuborildi. U shu yerda 30 kun turadi.', failed: 'Pulingiz yo‘qolmaydi: bepul qayta tayyorlang yoki pulni qaytarishni so‘rang.', rejected: 'Summa mos kelmadi. Farqni o‘tkazib, adminga yozing.',
      expired: '48 soat ichida to‘lov tasdiqlanmadi. To‘lagan bo‘lsangiz, adminga yozing.', refunded: 'Pul kartangizga qaytarildi.',
    } as Record<Status, string>,
    freeFailed: 'Bepul huquqingiz qaytdi. Qayta tayyorlab ko‘ring.',
    steps: { made: 'Buyurtma berildi', check: 'To‘lov tekshirilmoqda', paid: 'To‘lov tasdiqlandi', noPay: 'To‘lov kerak emas', bad: 'To‘lov rad etildi', queue: 'Navbatda', work: 'Tayyorlanmoqda', broke: 'Tayyorlashda xato', ready: 'Tayyor' },
    download: 'Faylni yuklab olish', again: 'Qayta tayyorlash', refund: 'Pulni qaytarishni so‘rash', repeat: 'Yana slayd tayyorlash', home: 'Bosh sahifaga qaytish', watermark: 'Oxirgi slaydda kichik “Yopdim” yozuvi bor. Obunada u bo‘lmaydi.',
    sample: 'Test rejimi: shu dizayndagi namuna fayl yuklanadi', look: 'Rasmda dizayn namunasi, sizning matningiz emas', progress: (a: number, b: number) => `${b} slayddan ${a} tasi tayyor`, missT: 'Buyurtma topilmadi',
    tConfirm: 'To‘lovni tasdiqlash', tReject: 'Rad etish', tFail: 'Xato bilan', tNote: 'Test: admin o‘rniga siz bosasiz',
  },
  orders: { title: 'Buyurtmalarim', active: 'Jarayonda', done: 'Tayyor', problem: 'Muammoli', emptyT: 'Hali buyurtma yo‘q', emptyX: 'Birinchi taqdimot bepul.', noneT: 'Bu yerda buyurtma yo‘q', errT: 'Buyurtmalar yuklanmadi' },
  plan: {
    title: 'Obuna', head: '30 kunlik obuna', text: 'Bir oyda bir nechta taqdimot kerak bo‘lsa, arzonroq tushadi.', active: (d: string) => `${d} gacha faol`, left: (a: number, b: number) => `${b} slayddan ${a} tasi qoldi`,
    extend: 'Uzaytirish', per: (p: string) => `1 slayd ${p}`, days: (n: number) => `${n} kun`, ask: 'Obuna so‘rash', f1: '“Yopdim” yozuvisiz, hamma dizayn ochiq', f2: 'Karta avtomatik yechilmaydi', f3: 'Uzaytirsangiz, qolgan slayd va kunlar qo‘shiladi',
    sheet: 'Obuna so‘rovi', sheetX: 'Admin to‘lovni tasdiqlagach, obuna yoqiladi.', emptyT: 'Hozir sotuvda tarif yo‘q', emptyX: 'Har taqdimotni alohida to‘lasangiz bo‘ladi.', errT: 'Tariflar yuklanmadi', tSub: 'Test: obunani yoqish', on: 'Obuna yoqildi',
  },
  settings: {
    title: 'Sozlamalar', lang: 'Ilova tili', theme: 'Ko‘rinish', auto: 'Avto', light: 'Yorug‘', dark: 'Tungi', wipe: 'Ma’lumotlarimni o‘chirish', wipeT: 'Hammasi o‘chirilsinmi?',
    wipeX: 'Buyurtmalar, fayllar va kurs ishi uchun yozgan ma’lumotlaringiz butunlay o‘chadi. Qolgan obuna slaydlari ham yo‘qoladi. Buni qaytarib bo‘lmaydi.', wipeOk: 'Butunlay o‘chirish', wiped: 'Ma’lumotlar o‘chirildi',
  },
  work: {
    title: 'Kurs ishi', card: '25–40 bet, Word yoki PDF', s1: 'Mavzuni yozing', s2: 'Hajm va tarkib', s3: 'Titul varag‘i', s3x: 'Bir marta yozasiz, keyingi kurs ishida o‘zi chiqadi.', lang: 'Kurs ishi qaysi tilda?',
    subjectPh: 'Masalan, Bank ishi', topicPh: 'Kafedra bergan mavzuni aynan yozing', pages: 'Sahifalar soni', word: 'Word', wordHint: 'tahrirlanadi',
    glossary: 'Glossariy', glossaryX: 'Asosiy atamalar izohi', appendix: 'Ilovalar', appendixX: 'Qo‘shimcha jadval va hujjatlar', extra: 'Kafedra talablari', extraPh: 'Masalan, 2-bobda bitta bank misolida tahlil bo‘lsin',
    toTitle: 'Titulga o‘tish', name: 'F.I.Sh.', namePh: 'Familiya Ism Sharif', university: 'OTM', universityPh: 'To‘liq nomi', faculty: 'Fakultet', department: 'Kafedra', direction: 'Yo‘nalish', course: 'Kurs', group: 'Guruh', lead: 'Ilmiy rahbar', leadHint: 'Bo‘sh qoldirsangiz, chiziq qo‘yiladi', city: 'Shahar', need: 'Bu maydonni to‘ldiring',
    note: 'Bu qoralama va yordamchi material. Manba topilmagan joyga “[manba kerak]” belgisi qo‘yiladi, uni o‘zingiz to‘ldirasiz.', hint: 'Bandni bosib tahrirlang. Bob ichida joyini almashtirsa bo‘ladi.', price: (p: string) => `Har bet ${p}`,
    generating: 'Boblar navbat bilan yozilmoqda. Odatda 20 daqiqagacha.', progress: (a: number, b: number) => `${b} betdan ${a} tasi tayyor`, sample: 'Test rejimi: kurs ishi fayli hali ulanmagan', repeat: 'Yana kurs ishi',
  },
  thesis: { title: 'BMI bo‘yicha so‘rov', text: 'Mavzuni yozing. Muddat va narxni admin siz bilan kelishadi.', topicPh: 'Masalan, Tijorat banklarida risklarni boshqarish' },
  errT: 'Ma’lumot yuklanmadi', errX: 'Internetni tekshirib, qayta urinib ko‘ring.',
  deckLang: { 'uz-Latn': ['O‘zbekcha', 'lotin'], 'uz-Cyrl': ['Ўзбекча', 'kirill'], ru: ['Русский', 'rus'], en: ['English', 'ingliz'] } as Record<DeckLang, [string, string]>,
  family: { akademik: 'Akademik', minimal: 'Minimal', tech: 'Tech', tabiat: 'Tabiat', tarixiy: 'Tarixiy', ijodiy: 'Ijodiy' } as Record<Family, string>,
  about: { akademik: 'Serif sarlavha, ingichka chiziqlar, oq fon', minimal: 'Yirik shrift, ko‘p bo‘sh joy, bitta rang', tech: 'To‘q fon, to‘r chiziqlar, kod shrifti', tabiat: 'Barg shakllari, iliq va yashil ranglar', tarixiy: 'Qog‘oz tusi, girih naqshi, peshtoq', ijodiy: 'Yorqin bloklar, katta raqamlar' } as Record<Family, string>,
  fits: { akademik: 'Huquq, pedagogika, iqtisod', minimal: 'Menejment, psixologiya', tech: 'Dasturlash, matematika, fizika', tabiat: 'Biologiya, tibbiyot, ekologiya', tarixiy: 'Tarix, adabiyot, san’at', ijodiy: 'Marketing, dizayn, chet tili' } as Record<Family, string>,
  locale: 'uz-Latn-UZ',
}
type Dict = typeof uz

const ru: Dict = {
  back: 'Назад', close: 'Закрыть', next: 'Продолжить', retry: 'Повторить', cancel: 'Отмена', undo: 'Вернуть', all: 'Все',
  sum: 'сум', free: 'Бесплатно', optional: 'необязательно', testMode: 'Тестовый режим',
  slides: (n) => ruCount(n, 'слайд', 'слайда', 'слайдов'),
  pages: (n) => `${n} стр.`,
  tabs: { home: 'Главная', orders: 'Заказы', plan: 'Подписка', settings: 'Настройки' },
  welcome: { title: 'Тема ваша, слайды наши', text: 'План, текст и дизайн в одном месте. Файл PowerPoint можно редактировать самому.', start: 'Начать', lang: 'Язык приложения' },
  home: {
    title: 'Закажите слайды за 2 минуты', text: 'Напишите тему, выберите дизайн, утвердите план.', order: 'Создать слайды',
    freeNote: 'Первая презентация бесплатно, до 10 слайдов', priceNote: (p) => `Каждый слайд ${p}`, subNote: (n) => `В подписке осталось: ${ruCount(n, 'слайд', 'слайда', 'слайдов')}`,
    designs: 'Дизайны', recent: 'Последние заказы', thesis: 'ВКР (дипломная работа)', thesisText: 'Условия обсуждаются с админом',
    empty: 'Заказов пока нет. Первый появится здесь.',
  },
  form: {
    title: 'Новые слайды', s1: 'Напишите тему', s2: 'Объём и файл', lang: 'На каком языке слайды?', subject: 'Предмет', subjectPh: 'Например, Биология',
    topic: 'Тема', topicPh: 'Например, Этапы фотосинтеза', topicHint: 'Чем точнее тема, тем лучше план', count: 'Количество слайдов', withTitle: 'с титульным',
    less: 'Убрать один', more: 'Добавить один', file: 'Тип файла', pptx: 'PowerPoint', pptxHint: 'можно менять', pdf: 'PDF', pdfHint: 'для печати',
    extra: 'Пожелания', extraPh: 'Например, нужны 3 таблицы', toDesign: 'Выбрать дизайн', errSubject: 'Напишите предмет', errTopic: 'Тема должна быть не короче 5 символов',
  },
  design: {
    title: 'Выбор дизайна', fit: (s) => `Подходит: ${s}`, every: 'Все дизайны', premium: 'Премиум', simple: 'Обычный', pick: 'Выбрать этот дизайн',
    subjects: 'Для предметов', emptyT: 'Здесь пока нет дизайнов', emptyX: 'Выберите другую группу.', errT: 'Дизайны не загрузились', makeOutline: 'Составить план',
    notFree: 'Премиум-дизайн не входит в бесплатную презентацию.',
    kinds: { title: 'Титул', columns: 'Колонки', data: 'Данные', summary: 'Выводы' },
  },
  outline: {
    title: 'План', making: 'Составляем план', makingX: 'Обычно это занимает до 30 секунд.', hint: 'Нажмите на пункт, чтобы изменить. Потяните слева, чтобы переставить.',
    add: 'Добавить пункт', again: 'Составить заново', left: (n) => `Сегодня можно составить заново ещё ${ruCount(n, 'раз', 'раза', 'раз')}`, ok: 'Утвердить план',
    min: 'Нужно не меньше 5 слайдов', max: 'Не больше 30 слайдов', removed: 'Пункт удалён', edit: 'изменить', del: 'удалить', move: 'переместить',
    unnamed: 'Без названия', failT: 'План не составлен', failX: 'Сервис не ответил. Ваши данные сохранены.', limitT: 'Лимит на сегодня исчерпан', limitX: 'В день можно составить 5 планов. Продолжите завтра.',
  },
  pay: {
    title: 'Оплата', order: (n) => `Заказ ${n}`, s1: 'Отправьте админу готовое сообщение', s2: 'Переведите деньги на карту, которую пришлёт админ', s3: 'Отправьте чек в тот же чат',
    message: 'Сообщение для админа', copy: 'Копировать', copied: 'Сообщение скопировано', copyFail: 'Не удалось скопировать. Выделите текст вручную.', write: 'Написать админу',
    note: 'Работа начнётся, когда админ увидит оплату. Если файл не получится, деньги вернутся полностью за 3 рабочих дня.', noAdmin: 'Тестовый режим: здесь откроется чат с админом',
  },
  status: {
    names: { awaiting_payment: 'Ожидает оплаты', queued: 'В очереди', generating: 'Готовится', done: 'Готово', failed: 'Не получилось', rejected: 'Оплата отклонена', expired: 'Срок истёк', refunded: 'Деньги возвращены' },
    text: {
      awaiting_payment: 'Админ проверит поступление денег, и заказ встанет в очередь.', queued: 'Приложение можно закрыть. Бот напишет, когда файл будет готов.', generating: 'Размещаем текст и дизайн. Обычно до 3 минут.',
      done: 'Файл также отправлен в чат с ботом. Здесь он хранится 30 дней.', failed: 'Деньги не пропадут: создайте заново бесплатно или запросите возврат.', rejected: 'Сумма не совпала. Доплатите разницу и напишите админу.',
      expired: 'Оплата не подтверждена за 48 часов. Если вы оплатили, напишите админу.', refunded: 'Деньги возвращены на вашу карту.',
    },
    freeFailed: 'Бесплатная попытка вернулась. Попробуйте ещё раз.',
    steps: { made: 'Заказ создан', check: 'Оплата проверяется', paid: 'Оплата подтверждена', noPay: 'Оплата не нужна', bad: 'Оплата отклонена', queue: 'В очереди', work: 'Готовится', broke: 'Ошибка при создании', ready: 'Готово' },
    download: 'Скачать файл', again: 'Создать заново', refund: 'Запросить возврат', repeat: 'Создать ещё слайды', home: 'На главную', watermark: 'На последнем слайде есть небольшая надпись «Yopdim». С подпиской её нет.',
    sample: 'Тестовый режим: скачается образец в этом дизайне', look: 'На картинке образец дизайна, не ваш текст', progress: (a, b) => `Готово ${a} из ${b}`, missT: 'Заказ не найден',
    tConfirm: 'Подтвердить оплату', tReject: 'Отклонить', tFail: 'С ошибкой', tNote: 'Тест: вы нажимаете вместо админа',
  },
  orders: { title: 'Мои заказы', active: 'В работе', done: 'Готовые', problem: 'С проблемой', emptyT: 'Заказов пока нет', emptyX: 'Первая презентация бесплатно.', noneT: 'Здесь пока пусто', errT: 'Заказы не загрузились' },
  plan: {
    title: 'Подписка', head: 'Подписка на 30 дней', text: 'Выгоднее, если в месяц нужно несколько презентаций.', active: (d) => `Активна до ${d}`, left: (a, b) => `Осталось ${a} из ${b}`,
    extend: 'Продлить', per: (p) => `1 слайд ${p}`, days: (n) => ruCount(n, 'день', 'дня', 'дней'), ask: 'Запросить подписку', f1: 'Без надписи «Yopdim», открыты все дизайны', f2: 'Деньги с карты не списываются автоматически', f3: 'При продлении оставшиеся слайды и дни сохраняются',
    sheet: 'Запрос подписки', sheetX: 'Подписка включится, когда админ подтвердит оплату.', emptyT: 'Сейчас тарифов нет', emptyX: 'Можно платить за каждую презентацию отдельно.', errT: 'Тарифы не загрузились', tSub: 'Тест: включить подписку', on: 'Подписка включена',
  },
  settings: {
    title: 'Настройки', lang: 'Язык приложения', theme: 'Оформление', auto: 'Авто', light: 'Светлое', dark: 'Тёмное', wipe: 'Удалить мои данные', wipeT: 'Удалить всё?',
    wipeX: 'Заказы, файлы и данные, которые вы вводили для курсовой, будут удалены навсегда. Оставшиеся слайды подписки тоже пропадут. Это нельзя отменить.', wipeOk: 'Удалить навсегда', wiped: 'Данные удалены',
  },
  work: {
    title: 'Курсовая работа', card: '25–40 страниц, Word или PDF', s1: 'Напишите тему', s2: 'Объём и состав', s3: 'Титульный лист', s3x: 'Заполните один раз, в следующей курсовой всё появится само.', lang: 'На каком языке курсовая?',
    subjectPh: 'Например, Банковское дело', topicPh: 'Напишите тему точно, как дала кафедра', pages: 'Количество страниц', word: 'Word', wordHint: 'можно менять',
    glossary: 'Глоссарий', glossaryX: 'Пояснение основных терминов', appendix: 'Приложения', appendixX: 'Дополнительные таблицы и документы', extra: 'Требования кафедры', extraPh: 'Например, во 2-й главе анализ на примере одного банка',
    toTitle: 'К титульному листу', name: 'Ф.И.О.', namePh: 'Фамилия Имя Отчество', university: 'ВУЗ', universityPh: 'Полное название', faculty: 'Факультет', department: 'Кафедра', direction: 'Направление', course: 'Курс', group: 'Группа', lead: 'Научный руководитель', leadHint: 'Если оставить пустым, будет линия', city: 'Город', need: 'Заполните это поле',
    note: 'Это черновик и вспомогательный материал. Где источник не найден, стоит отметка «[manba kerak]», её вы заполните сами.', hint: 'Нажмите на пункт, чтобы изменить. Внутри главы пункты можно переставлять.', price: (p) => `Страница ${p}`,
    generating: 'Главы пишутся по очереди. Обычно до 20 минут.', progress: (a, b) => `Готово ${a} из ${b} стр.`, sample: 'Тестовый режим: файл курсовой ещё не подключён', repeat: 'Ещё одна курсовая',
  },
  thesis: { title: 'Запрос по ВКР', text: 'Напишите тему. Срок и цену админ обсудит с вами.', topicPh: 'Например, Управление рисками в коммерческих банках' },
  errT: 'Данные не загрузились', errX: 'Проверьте интернет и попробуйте ещё раз.',
  deckLang: { 'uz-Latn': ['O‘zbekcha', 'латиница'], 'uz-Cyrl': ['Ўзбекча', 'кириллица'], ru: ['Русский', 'русский'], en: ['English', 'английский'] },
  family: { akademik: 'Академичный', minimal: 'Минимализм', tech: 'Технологии', tabiat: 'Природа', tarixiy: 'История', ijodiy: 'Креатив' },
  about: { akademik: 'Шрифт с засечками, тонкие линии, белый фон', minimal: 'Крупный шрифт, много воздуха, один цвет', tech: 'Тёмный фон, сетка, моноширинный шрифт', tabiat: 'Листья, тёплые и зелёные цвета', tarixiy: 'Бумага, узор гирих, арки', ijodiy: 'Яркие блоки, крупные цифры' },
  fits: { akademik: 'Право, педагогика, экономика', minimal: 'Менеджмент, психология', tech: 'Программирование, математика, физика', tabiat: 'Биология, медицина, экология', tarixiy: 'История, литература, искусство', ijodiy: 'Маркетинг, дизайн, языки' },
  locale: 'ru-RU',
}

export const dict: Record<AppLang, Dict> = { uz, ru }
export type T = Dict
export const money = (n: number, t: T) => `${String(n).replace(/\B(?=(\d{3})+$)/g, '\u00a0')}\u00a0${t.sum}`

const MONTHS_UZ = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr']
export const day = (iso: string, lang: AppLang) => {
  const d = new Date(iso)
  return lang === 'uz' ? `${d.getDate()}-${MONTHS_UZ[d.getMonth()]}` : new Intl.DateTimeFormat('ru-RU', { day: 'numeric', month: 'long' }).format(d)
}
