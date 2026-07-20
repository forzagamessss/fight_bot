import random
import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
import database as db

router = Router()

ARENA_EVENTS = [
    "🔥 **Огненная геенна**: Из разломов арены вырываются языки пламени! Все участники получают по 5 урона.",
    "🌩️ **Вспышка молнии**: Молния бьет в центр поля боя! Быстрейший боец получает урон от электричества.",
    "🌫️ **Густой туман**: Видимость упала до нуля. Шанс уклонения всех бойцов увеличивается на 15% на следующий ход.",
    "🩸 **Кровавое безумие**: Боги войны жаждут зрелищ! Сила всех критических ударов удвоена!",
    "🛡️ **Божественный щит**: Небесный свет ненадолго защищает участников от прямого урона."
]

def generate_duel_log(c1: dict, c2: dict) -> str:
    hp1, hp2 = c1["hp"], c2["hp"]
    name1, name2 = c1["name"], c2["name"]

    log = [f"⚔️ **ДУЭЛЬ НАЧИНАЕТСЯ!**\n🔴 **{name1}** (HP: {hp1}) VS 🔵 **{name2}** (HP: {hp2})\n"]

    # Инициатива
    init1 = random.randint(1, 20)
    init2 = random.randint(1, 20)
    if init1 >= init2:
        attacker, defender = c1, c2
        hp_att, hp_def = hp1, hp2
        att_color, def_color = "🔴", "🔵"
    else:
        attacker, defender = c2, c1
        hp_att, hp_def = hp2, hp1
        att_color, def_color = "🔵", "🔴"

    log.append(f"🎲 Инициатива: {att_color} {attacker['name']} ходит первым! (Бросок: {max(init1, init2)} vs {min(init1, init2)})\n")

    round_num = 1
    max_rounds = 25

    while hp_att > 0 and hp_def > 0 and round_num <= max_rounds:
        log.append(f"--- **Раунд {round_num}** ---")

        # Проверка уклонения
        evasion_roll = random.randint(1, 100)
        if evasion_roll <= defender.get("evasion", 5):
            log.append(f"💨 {def_color} **{defender['name']}** ловко уклоняется от атаки!")
        else:
            # Расчет урона
            is_crit = random.randint(1, 100) <= attacker.get("crit_chance", 10)
            base_dmg = random.randint(attacker["atk_min"], attacker["atk_max"])

            # Шанс использования спецприема (25%)
            used_skill = random.randint(1, 100) <= 25
            skill_dmg = attacker.get("skill_bonus", 10) if used_skill else 0

            raw_dmg = (base_dmg + skill_dmg) * (2 if is_crit else 1)
            final_dmg = max(1, raw_dmg - defender.get("armor", 0))

            hp_def -= final_dmg

            crit_text = " 💥 **КРИТИЧЕСКИЙ УДАР!**" if is_crit else ""
            skill_text = f" ✨ *[Спецприём: {attacker['skill_name']}!]*" if used_skill else ""

            log.append(
                f"{att_color} **{attacker['name']}** атакует {def_color} **{defender['name']}**!{skill_text}{crit_text}\n"
                f"   Урон: **{final_dmg}** (Броня поглотила {defender.get('armor', 0)}). У {defender['name']} осталось **{max(0, hp_def)}** HP."
            )

        if hp_def <= 0:
            log.append(f"\n🏆 **ПОБЕДИТЕЛЬ: {att_color} {attacker['name']}!** (Осталось HP: {hp_att})")
            break

        # Смена ходов
        attacker, defender = defender, attacker
        hp_att, hp_def = hp_def, hp_att
        att_color, def_color = def_color, att_color
        round_num += 1

    if round_num > max_rounds and hp_att > 0 and hp_def > 0:
        log.append("\n⏳ **Ничья!** Бой затянулся, и оба бойца пали от изнеможения.")

    return "\n".join(log)

@router.message(F.text == "⚔️ Авто-Дуэль (1v1)")
@router.message(Command("duel"))
async def start_duel_menu(message: Message):
    chars = await db.get_user_characters(message.from_user.id)
    if len(chars) < 2:
        # Предлагаем добавить случайных соперников из пресетов
        kb = [
            [InlineKeyboardButton(text="🎲 Сразиться с пресетом (Маг)", callback_data="duel_preset_маг")],
            [InlineKeyboardButton(text="🎲 Сразиться с пресетом (Воин)", callback_data="duel_preset_воин")],
            [InlineKeyboardButton(text="➕ Создать ещё персонажа", callback_data="add_char_menu")]
        ]
        await message.answer(
            "⚔️ Для дуэли нужно как минимум 2 персонажа.\n"
            "Вы можете создать еще одного или выставить своего против бота-пресета!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=kb)
        )
        return

    kb = []
    for c in chars:
        kb.append([InlineKeyboardButton(text=f"🥊 Выбрать {c['name']} ({c['class_name']})", callback_data=f"select_p1_{c['id']}")])

    await message.answer("⚔️ **Выберите первого бойца для дуэли:**", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb), parse_mode="Markdown")

@router.callback_query(F.data.startswith("select_p1_"))
async def select_p1(callback: CallbackQuery):
    p1_id = int(callback.data.split("_")[2])
    chars = await db.get_user_characters(callback.from_user.id)

    kb = []
    for c in chars:
        if c['id'] != p1_id:
            kb.append([InlineKeyboardButton(text=f"🥊 Против {c['name']} ({c['class_name']})", callback_data=f"fight_{p1_id}_{c['id']}")])

    kb.append([InlineKeyboardButton(text="👾 Против Случайного Бота", callback_data=f"fight_{p1_id}_bot")])

    await callback.message.edit_text("⚔️ **Теперь выберите соперника:**", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("fight_"))
async def run_fight(callback: CallbackQuery):
    parts = callback.data.split("_")
    p1_id = int(parts[1])

    c1 = await db.get_character_by_id(p1_id)
    if not c1:
        await callback.answer("Ошибка: боец не найден", show_alert=True)
        return

    if parts[2] == "bot":
        preset_key = random.choice(list(db.PRESETS.keys()))
        bot_data = db.PRESETS[preset_key]
        c2 = {
            "name": f"Бот-{bot_data['name']}",
            "class_name": bot_data["class_name"],
            "hp": bot_data["hp"],
            "atk_min": bot_data["atk_min"],
            "atk_max": bot_data["atk_max"],
            "armor": bot_data["armor"],
            "crit_chance": bot_data["crit_chance"],
            "evasion": bot_data["evasion"],
            "skill_name": bot_data["skill_name"],
            "skill_bonus": bot_data["skill_bonus"]
        }
    else:
        p2_id = int(parts[2])
        c2 = await db.get_character_by_id(p2_id)

    if not c2:
        await callback.answer("Ошибка второго бойца", show_alert=True)
        return

    await callback.message.edit_text("⚔️ *Генерация и просчет дуэли...*", parse_mode="Markdown")
    await asyncio.sleep(1)

    fight_log = generate_duel_log(c1, c2)
    await callback.message.edit_text(fight_log, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("duel_preset_"))
async def duel_preset_direct(callback: CallbackQuery):
    preset_key = callback.data.split("_")[2]
    chars = await db.get_user_characters(callback.from_user.id)
    if not chars:
        # Создаем быстрого пресета для юзера
        p_id = await db.add_preset_character(callback.from_user.id, "воин")
        c1 = await db.get_character_by_id(p_id)
    else:
        c1 = chars[0]

    bot_data = db.PRESETS[preset_key]
    c2 = {
        "name": f"Арена-{bot_data['name']}",
        "class_name": bot_data["class_name"],
        "hp": bot_data["hp"],
        "atk_min": bot_data["atk_min"],
        "atk_max": bot_data["atk_max"],
        "armor": bot_data["armor"],
        "crit_chance": bot_data["crit_chance"],
        "evasion": bot_data["evasion"],
        "skill_name": bot_data["skill_name"],
        "skill_bonus": bot_data["skill_bonus"]
    }

    log = generate_duel_log(c1, c2)
    await callback.message.edit_text(log, parse_mode="Markdown")
    await callback.answer()

@router.message(F.text == "👑 Королевская Битва")
async def battle_royale(message: Message):
    user_chars = await db.get_user_characters(message.from_user.id)

    # Собираем список участников (юзер персонажи + заполняем ботами до 5-6 участников)
    fighters = []
    for c in user_chars:
        fighters.append({
            "name": c["name"],
            "hp": c["hp"],
            "atk_min": c["atk_min"],
            "atk_max": c["atk_max"],
            "armor": c["armor"]
        })

    # Добавляем ботов для интересного махача
    bot_names = ["Тёмный Властелин", "Безумный Орк", "Древний Скелет", "Теневой Клинок", "Лесной Страж"]
    while len(fighters) < 5:
        b_name = bot_names.pop()
        fighters.append({
            "name": b_name,
            "hp": random.randint(70, 110),
            "atk_min": random.randint(10, 15),
            "atk_max": random.randint(18, 26),
            "armor": random.randint(1, 4)
        })

    report = ["👑 **КОРОЛЕВСКАЯ БИТВА (BATTLE ROYALE)** 👑"]
    report.append("Участники: " + ", ".join([f"**{f['name']}**" for f in fighters]) + "\n")

    round_cnt = 1
    while len(fighters) > 1 and round_cnt <= 10:
        report.append(f"🔔 **Раунд {round_cnt}:**")

        # Аренное событие (шанс 40%)
        if random.randint(1, 100) <= 40:
            ev = random.choice(ARENA_EVENTS)
            report.append(f"  {ev}")
            for f in fighters:
                f["hp"] -= 5

        # Удаляем погибших от арены
        fighters = [f for f in fighters if f["hp"] > 0]
        if len(fighters) <= 1:
            break

        # Рандомная стычка
        f1, f2 = random.sample(fighters, 2)
        dmg = max(1, random.randint(f1["atk_min"], f1["atk_max"]) - f2["armor"])
        f2["hp"] -= dmg
        report.append(f"⚔️ **{f1['name']}** нападает на **{f2['name']}** и наносит **{dmg}** урона! (У {f2['name']} осталось {max(0, f2['hp'])} HP)")

        if f2["hp"] <= 0:
            report.append(f"💀 **{f2['name']}** выбывает из Королевской Битвы!")
            fighters.remove(f2)

        round_cnt += 1

    if fighters:
        winner = fighters[0]
        report.append(f"\n🎉 **ПОБЕДИТЕЛЬ КОРОЛЕВСКОЙ БИТВЫ: {winner['name']}!** (Сохранил {max(1, winner['hp'])} HP)")
    else:
        report.append("\n💀 Все участники погибли на опасной арене!")

    await message.answer("\n".join(report), parse_mode="Markdown")
