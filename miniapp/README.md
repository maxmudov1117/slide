# Yopdim Mini App

React + TypeScript + Vite. Server bilan `src/api/index.ts` orqali gaplashadi; narx va holatni faqat server hal qiladi.

- `src/i18n.ts`: hamma matn. Kirill varianti lotindan o‘zi hosil bo‘ladi (`src/cyrl.ts`).
- `src/tokens.css`: ranglar va o‘lchamlar.
- `public/themes`: haqiqiy PPTX fayllardan olingan rasmlar.

Tekshirish sahifalari (dev server va `docker compose` ishlab turganda):

- `/tests/flow.html?part=1`, `2`, `3`, `4`, `5`, `6`, `7`: talaba yo‘li, haqiqiy server bilan
- `/tests/check.html?set=1`, `2`, `3` (`4`, `5`: matn ikki baravar katta): toshish, tugma o‘lchami, kontrast; hamma holat, uch til, ikki rejim
- `/tests/shots.html?set=1` … `11`: ekranlar yonma-yon (`&look=light&w=360&text=2`)

Yuklanish, xato va bo‘sh holatlar: `?force=loading`, `?force=error`, `?force=empty`.
