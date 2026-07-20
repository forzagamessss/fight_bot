from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

def main_keyboard() -> ReplyKeyboardMarkup:
    kb = [
        [KeyboardButton(text="🎭 Мои персонажи"), KeyboardButton(text="➕ Создать персонажа")],
        [KeyboardButton(text="⚔️ Авто-Дуэль (1v1)"), KeyboardButton(text="👑 Королевская Битва")],
        [KeyboardButton(text="🎲 Бросок дайса"), KeyboardButton(text="🔮 Событие арены")],
        [KeyboardButton(text="ℹ️ Помощь и Инфо")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

@router.message(CommandStart())
async def cmd_start(message: Message):
    welcome_text = (
        "⚔️ **Добро пожаловать в Боевой Рандомайзер Ролевика!** ⚔️\n\n"
        "Этот бот создан для автоматизации и случайных генераций в вашей ролевой игре (RP):\n"
        "• 🎭 **Персонажи**: Создавайте уникальных бойцов или выбирайте готовые классы.\n"
        "• ⚔️ **Дуэли 1 на 1**: Симуляция пошагового сражения с кубиками, броней, критическим уроном и спецатаками.\n"
        "• 👑 **Королевская Битва**: Рандомные матчи на выбывание с опасными событиями на арене.\n"
        "• 🎲 **Дайсы**: Броски от d4 до d100 с возможностью добавлять модификаторы (`/roll d20+5`).\n"
        "• 🌐 **Стабильность из РФ**: Полная поддержка SOCKS5/HTTP прокси.\n\n"
        "Используйте меню ниже для начала!"
    )
    await message.answer(welcome_text, reply_markup=main_keyboard(), parse_mode="Markdown")

@router.message(F.text == "ℹ️ Помощь и Инфо")
@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = (
        "📖 **Справка по использованию бота:**\n\n"
        "**Команды дайсов:**\n"
        "• `/roll` или `/r` — бросок стандартного d20.\n"
        "• `/roll 2d6+3` — бросить 2 кубика d6 с прибавкой +3.\n"
        "• `/roll d100` — процентный бросок (от 1 до 100).\n"
        "• `/adv` — бросок d20 с преимуществом (выбирается наибольший результат).\n"
        "• `/dis` — бросок d20 с помехой (выбирается наименьший результат).\n\n"
        "**Команды боёв:**\n"
        "• `/duel` — начать быструю дуэль между своими персонажами.\n"
        "• `/event` — сгенерировать случайный арендный случай или погоду.\n\n"
        "🔒 **Подключение из РФ:**\n"
        "Если у вас возникают проблемы с доставкой сообщений бота, убедитесь, что в файле `.env` настроена переменная `PROXY_URL` (SOCKS5 или HTTP прокси)."
    )
    await message.answer(help_text, parse_mode="Markdown")
