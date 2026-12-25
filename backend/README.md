# Yopdim backend

Ishga tushirish: [../README.md](../README.md). API hujjati: `/api/v1/schema/` (OpenAPI).

| Ilova | Vazifa |
|---|---|
| `apps/accounts` | Telegram kirishi, mijoz, operator, sozlamalar, xato formati |
| `apps/catalog` | theme’lar va narx |
| `apps/orders` | buyurtma. `transitions.py`: holat faqat shu yerda o‘zgaradi. `services.py`: to‘lov va reja qoidalari. `generation.py`: rejadan faylgacha. `monitor.py`: ogohlantirish |
| `apps/panel` | boshqaruv paneli: Bugun, Pul, menyu, ko‘rinish |
| `apps/bots` | mijoz boti (`customer.py`) va admin bot (`admin_bot.py`, `cards.py`) |
| `apps/works` | kurs ishi: `ai.py` reja va boblar, `docx.py` Word fayl, `render.py` mundarija betlari va tekshiruv |
| `apps/decks` | AI matni va PPTX/PDF yasash |

Buyruqni shu papkadagi kod bilan ishga tushirish:

```bash
./dev.sh pytest -q
```

```bash
./dev.sh python -m tools.acceptance
```

`python -m tools.load 20` ishlab turgan tizimda 20 ta buyurtmani birdan tasdiqlaydi (faqat sinov rejimida). `tools/build_<kod>.py` theme shablonini noldan yasaydi: `./dev.sh python -m tools.build_tabiat_01`.
