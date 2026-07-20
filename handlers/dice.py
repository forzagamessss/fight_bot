import re
import random
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

router = Router()

RP_EVENTS = [
    "🌩️ **Неожиданная гроза**: Начинается ливень. Земля превращается в грязь, усложняя передвижение.",
    "☀️ **Палящее солнце**: Жара снижает выносливость бойцов. Все получают -1 к броскам на инициативу.",
    "💥 **Детонация магии**: В воздухе витает нестабильная магия. Каждое заклинание с вероятностью 20% взрывается в руках кастера!",
    "🏛️ **Древний алтарь**: Из земли поднимается святилище. Боец, первым подошедший к нему, получит +10 HP.",
    "🐺 **Дикие звери**: Края арены наполняются воем волков. Не стоит отходить слишком далеко от центра!",
    "🔮 **Таинственный туман**: Появляется марево. Заклинания промахиваются чаще, но метательное оружие летит быстрее.",
    "⚡ **Критический поворот**: Неожиданное прозрение одного из бойцов! Следующий удар будет гарантированно критическим."
]

def parse_and_roll(dice_str: str):
    # Паттерн типа 2d6+3, d20, 1d100-5
    pattern = r"^(\d+)?d(\d+)([\+\-]\d+)?$"
    match = re.match(pattern, dice_str.lower().replace(" ", ""))
    if not match:
        return None

    count = int(match.group(1)) if match.group(1) else 1
    sides = int(match.group(2))
    mod = int(match.group(3)) if match.group(3) else 0

    if count < 1 or count > 50 or sides < 2 or sides > 1000:
        return "out_of_bounds"

    rolls = [random.randint(1, sides) for _ in range(count)]
    total = sum(rolls) + mod
    return {
        "count": count,
        "sides": sides,
        "mod": mod,
        "rolls": rolls,
        "total": total
    }

@router.message(F.text == "🎲 Бросок дайса")
@router.message(Command("roll"), Command("r"))
async def cmd_roll(message: Message):
    args = message.text.split(maxsplit=1)
    dice_expr = args[1] if len(args) > 1 else "d20"

    res = parse_and_roll(dice_expr)
    if res == "out_of_bounds":
        await message.answer("⚠️ Ограничение: количество кубиков от 1 до 50, граней от 2 до 1000!")
        return
    elif res is None:
        await message.answer(
            "⚠️ Неверный формат дайса!\n"
            "Примеры: `/roll`, `/roll d20`, `/roll 2d6+3`, `/roll 1d100-5`",
            parse_mode="Markdown"
        )
        return

    mod_str = f" ({res['mod']:+d})" if res['mod'] != 0 else ""
    rolls_str = ", ".join(map(str, res['rolls']))

    if res['count'] == 1 and res['mod'] == 0:
        text = f"🎲 **Бросок d{res['sides']}:** **{res['total']}**"
    else:
        text = f"🎲 **Бросок {res['count']}d{res['sides']}{mod_str}:**\nБроски: `[{rolls_str}]` {mod_str}\nИтог: **{res['total']}**"

    await message.answer(text, parse_mode="Markdown")

@router.message(Command("adv"))
async def cmd_advantage(message: Message):
    r1 = random.randint(1, 20)
    r2 = random.randint(1, 20)
    best = max(r1, r2)
    await message.answer(
        f"🎯 **Бросок с Преимуществом (2d20):**\n"
        f"Варианты: `{r1}` и `{r2}`\n"
        f"Выбран лучший результат: **{best}**",
        parse_mode="Markdown"
    )

@router.message(Command("dis"))
async def cmd_disadvantage(message: Message):
    r1 = random.randint(1, 20)
    r2 = random.randint(1, 20)
    worst = min(r1, r2)
    await message.answer(
        f"⚠️ **Бросок с Помехой (2d20):**\n"
        f"Варианты: `{r1}` и `{r2}`\n"
        f"Выбран худший результат: **{worst}**",
        parse_mode="Markdown"
    )

@router.message(F.text == "🔮 Событие арены")
@router.message(Command("event"))
async def cmd_arena_event(message: Message):
    event = random.choice(RP_EVENTS)
    await message.answer(f"🔮 **Генератор событий ролевого боя:**\n\n{event}", parse_mode="Markdown")
