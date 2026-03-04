import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.filters import CommandStart, Command

# ─────────────────────────────────────────────
#  CONFIG — замени токен на свой!
# ─────────────────────────────────────────────
BOT_TOKEN = "8686644231:AAHLRPVtrag2NsL6wU_Ucf6WSUAdi5jjSeI"
ADMIN_CHAT_ID = 557015387

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# ═══════════════════════════════════════════════
#  СОСТОЯНИЯ
# ═══════════════════════════════════════════════

class Form(StatesGroup):
    nick = State()
    age = State()
    source = State()
    friend_nick = State()
    activity = State()
    rules = State()


# ═══════════════════════════════════════════════
#  ХЕЛПЕРЫ
# ═══════════════════════════════════════════════

HEADER = "🌿 *ClouCat Worlds* — Заявка на вступление\n· · · · · · · · · · ·\n\n"

def progress(step: int) -> str:
    dots = "".join("🟢" if i < step else "⚪️" for i in range(5))
    return f"{dots}  Шаг {step}/5\n\n"

def kb(*rows: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=label, callback_data=data) for label, data in row]
            for row in rows
        ]
    )


# ═══════════════════════════════════════════════
#  /start
# ═══════════════════════════════════════════════

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Form.nick)
    await message.answer(
        HEADER
        + "Привет, путник! 🐱☁️\n\n"
        "Ты подаёшь заявку на *ванильный сервер ClouCat Worlds*.\n"
        "Ответь честно — это займёт всего минуту.\n\n"
        "· · · · · · · · · · ·\n"
        + progress(1)
        + "✏️ *Как тебя зовут в Minecraft?*\nВведи свой ник:",
        parse_mode="Markdown"
    )


# ═══════════════════════════════════════════════
#  ШАГ 1 — НИК
# ═══════════════════════════════════════════════

@dp.message(Form.nick)
async def step_nick(message: Message, state: FSMContext):
    await state.update_data(nick=message.text.strip())
    await state.set_state(Form.age)
    await message.answer(
        HEADER + progress(2) +
        "🎂 *Сколько тебе лет?*\nУкажи свой реальный возраст:",
        parse_mode="Markdown"
    )


# ═══════════════════════════════════════════════
#  ШАГ 2 — ВОЗРАСТ
# ═══════════════════════════════════════════════

@dp.message(Form.age)
async def step_age(message: Message, state: FSMContext):
    text = message.text.strip()
    if not text.isdigit() or not (5 <= int(text) <= 99):
        await message.answer("⚠️ Пожалуйста, введи корректный возраст (число от 5 до 99):")
        return

    await state.update_data(age=text)
    await state.set_state(Form.source)
    await message.answer(
        HEADER + progress(3) +
        "🔍 *Откуда ты узнал(а) про ClouCat Worlds?*",
        parse_mode="Markdown",
        reply_markup=kb(
            [("📱 TikTok", "source_tiktok")],
            [("👫 От друга", "source_friend")],
        )
    )


# ═══════════════════════════════════════════════
#  ШАГ 3 — ИСТОЧНИК
# ═══════════════════════════════════════════════

@dp.callback_query(Form.source, F.data.in_({"source_tiktok", "source_friend"}))
async def step_source(call: CallbackQuery, state: FSMContext):
    await call.answer()

    if call.data == "source_tiktok":
        await state.update_data(source="TikTok 📱", friend_nick="—")
        await state.set_state(Form.activity)
        await call.message.edit_text(
            HEADER + progress(4) +
            "⛏️ *Чем бы ты хотел(а) заниматься на сервере?*\n\n"
            "Расскажи в нескольких словах: строить, фармить, исследовать, общаться и т.д.",
            parse_mode="Markdown"
        )

    else:
        await state.update_data(source="От друга 👫")
        await state.set_state(Form.friend_nick)
        await call.message.edit_text(
            HEADER + progress(3) +
            "👥 *Как зовут твоего друга в Minecraft?*\nВведи его ник:",
            parse_mode="Markdown"
        )


# ═══════════════════════════════════════════════
#  ШАГ 3б — НИК ДРУГА
# ═══════════════════════════════════════════════

@dp.message(Form.friend_nick)
async def step_friend_nick(message: Message, state: FSMContext):
    await state.update_data(friend_nick=message.text.strip())
    await state.set_state(Form.activity)
    await message.answer(
        HEADER + progress(4) +
        "⛏️ *Чем бы ты хотел(а) заниматься на сервере?*\n\n"
        "Расскажи в нескольких словах: строить, фармить, исследовать, общаться и т.д.",
        parse_mode="Markdown"
    )


# ═══════════════════════════════════════════════
#  ШАГ 4 — ПЛАНЫ
# ═══════════════════════════════════════════════

@dp.message(Form.activity)
async def step_activity(message: Message, state: FSMContext):
    await state.update_data(activity=message.text.strip())
    await state.set_state(Form.rules)
    await message.answer(
        HEADER + progress(5) +
        "📜 *Последний шаг!*\n\n"
        "Ты ознакомился(ась) с правилами сервера в нашем Telegram-канале?",
        parse_mode="Markdown",
        reply_markup=kb(
            [("✅ Да, ознакомился(ась)!", "rules_yes")],
            [("❌ Нет, ещё не читал(а)", "rules_no")],
        )
    )


# ═══════════════════════════════════════════════
#  ШАГ 5 — ПРАВИЛА
# ═══════════════════════════════════════════════

@dp.callback_query(Form.rules, F.data.in_({"rules_yes", "rules_no"}))
async def step_rules(call: CallbackQuery, state: FSMContext):
    await call.answer()

    if call.data == "rules_no":
        await call.message.edit_text(
            "📌 Пожалуйста, сначала ознакомься с правилами в нашем канале, "
            "а потом возвращайся! 😊\n\n"
            "Нажми кнопку, когда будешь готов(а):",
            reply_markup=kb([("✅ Ознакомился(ась)!", "rules_yes")])
        )
        return

    data = await state.get_data()
    await state.clear()

    user = call.from_user
    tg_link = f"@{user.username}" if user.username else f"[{user.full_name}](tg://user?id={user.id})"

    # ── Пользователю ──
    await call.message.edit_text(
        "🎉 *Заявка отправлена!*\n\n"
        "Спасибо, что хочешь присоединиться к *ClouCat Worlds*! ☁️🐱\n"
        "Мы рассмотрим твою заявку и свяжемся с тобой.\n\n"
        "· · · · · · · · · · ·\n"
        "📋 *Твоя заявка:*\n"
        f"▸ Ник: `{data['nick']}`\n"
        f"▸ Возраст: {data['age']}\n"
        f"▸ Источник: {data['source']}\n"
        f"▸ Ник друга: `{data.get('friend_nick', '—')}`\n"
        f"▸ Планы: {data['activity']}\n"
        f"▸ Правила: ознакомился(ась) ✅\n"
        "· · · · · · · · · · ·\n"
        "_Ожидай ответа! 🌿_",
        parse_mode="Markdown"
    )

    # ── Админу ──
    admin_text = (
        "🆕 *Новая заявка — ClouCat Worlds*\n"
        "· · · · · · · · · · ·\n"
        f"👤 *Telegram:* {tg_link} (`{user.id}`)\n"
        f"📛 *Имя в TG:* {user.full_name}\n"
        "· · · · · · · · · · ·\n"
        f"⛏️ *Ник MC:* `{data['nick']}`\n"
        f"🎂 *Возраст:* {data['age']}\n"
        f"🔍 *Источник:* {data['source']}\n"
        f"👫 *Ник друга:* `{data.get('friend_nick', '—')}`\n"
        f"🎮 *Планы:* {data['activity']}\n"
        f"📜 *Правила:* ознакомился(ась) ✅\n"
        "· · · · · · · · · · ·"
    )
    try:
        await bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text=admin_text,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Не удалось отправить заявку админу: {e}")


# ═══════════════════════════════════════════════
#  ОТМЕНА
# ═══════════════════════════════════════════════

@dp.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Заявка отменена. Напиши /start чтобы начать заново.")


# ═══════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════

async def main():
    print("🟢 ClouCat Worlds Bot (aiogram) запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())