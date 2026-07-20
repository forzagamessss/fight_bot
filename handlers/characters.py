from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import database as db

router = Router()

class CharacterCreation(StatesGroup):
    name = State()
    class_name = State()
    hp = State()
    atk = State()
    armor = State()
    crit = State()
    evasion = State()
    skill = State()

# Inline клавиатура для готовых пресетов
def presets_keyboard() -> InlineKeyboardMarkup:
    kb = [
        [
            InlineKeyboardButton(text="⚔️ Воин", callback_data="preset_воин"),
            InlineKeyboardButton(text="🔮 Маг", callback_data="preset_маг"),
        ],
        [
            InlineKeyboardButton(text="🗡️ Разбойник", callback_data="preset_разбойник"),
            InlineKeyboardButton(text="🛡️ Паладин", callback_data="preset_паладин"),
        ],
        [
            InlineKeyboardButton(text="🏹 Лучник", callback_data="preset_лучник"),
        ],
        [
            InlineKeyboardButton(text="✍️ Создать своего (с нуля)", callback_data="create_custom")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# Просмотр списка персонажей
@router.message(F.text == "🎭 Мои персонажи")
async def list_characters(message: Message):
    characters = await db.get_user_characters(message.from_user.id)
    if not characters:
        await message.answer(
            "😔 У вас пока нет персонажей.\n"
            "Вы можете выбрать готового персонажа или создать своего с уникальными характеристиками!",
            reply_markup=presets_keyboard()
        )
        return

    text = "🎭 **Ваши персонажи:**\n\n"
    kb = []
    for c in characters:
        text += (
            f"🔹 **{c['name']}** ({c['class_name']})\n"
            f"  ❤️ HP: {c['hp']} | ⚔️ Атака: {c['atk_min']}-{c['atk_max']} | 🛡️ Броня: {c['armor']}\n"
            f"  🎯 Крит: {c['crit_chance']}% | 💨 Уклонение: {c['evasion']}%\n"
            f"  ✨ Спецприем: _{c['skill_name']}_ (+{c['skill_bonus']})\n\n"
        )
        kb.append([
            InlineKeyboardButton(text=f"🔍 Карточка: {c['name']}", callback_data=f"view_char_{c['id']}"),
            InlineKeyboardButton(text=f"🗑️ Удалить", callback_data=f"del_char_{c['id']}")
        ])

    kb.append([InlineKeyboardButton(text="➕ Добавить персонажа", callback_data="add_char_menu")])
    await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb), parse_mode="Markdown")

@router.callback_query(F.data == "add_char_menu")
async def add_char_menu(callback: CallbackQuery):
    await callback.message.answer(
        "Выберите готовый класс или создайте уникального персонажа:",
        reply_markup=presets_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data.startswith("preset_"))
async def add_preset_handler(callback: CallbackQuery):
    preset_key = callback.data.split("_")[1]
    char_id = await db.add_preset_character(callback.from_user.id, preset_key)
    if char_id:
        preset_info = db.PRESETS[preset_key]
        await callback.message.edit_text(
            f"✅ Персонаж **{preset_info['name']}** успешно добавлен в ваш ростер!\n"
            f"Используйте кнопку '🎭 Мои персонажи', чтобы посмотреть параметры.",
            parse_mode="Markdown"
        )
    else:
        await callback.message.edit_text("❌ Ошибка при добавлении пресета.")
    await callback.answer()

@router.message(F.text == "➕ Создать персонажа")
async def start_custom_creation(message: Message, state: FSMContext):
    await message.answer("Вы можете выбрать готовый пресет или ввести данные вручную:", reply_markup=presets_keyboard())

@router.callback_query(F.data == "create_custom")
async def start_fsm(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CharacterCreation.name)
    await callback.message.edit_text("✍️ Шаг 1 из 7: Введите **Имя персонажа** (например: *Геральт*):", parse_mode="Markdown")
    await callback.answer()

@router.message(CharacterCreation.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(CharacterCreation.class_name)
    await message.answer("🏷️ Шаг 2 из 7: Введите **Класс или Титул** (например: *Ведьмак*, *Демон*, *Киборг*):", parse_mode="Markdown")

@router.message(CharacterCreation.class_name)
async def process_class(message: Message, state: FSMContext):
    await state.update_data(class_name=message.text.strip())
    await state.set_state(CharacterCreation.hp)
    await message.answer("❤️ Шаг 3 из 7: Введите максимальное количество **Здоровья (HP)** (число, например: 100):", parse_mode="Markdown")

@router.message(CharacterCreation.hp)
async def process_hp(message: Message, state: FSMContext):
    if not message.text.isdigit() or int(message.text) <= 0:
        await message.answer("⚠️ Пожалуйста, введите положительное целое число для HP!")
        return
    await state.update_data(hp=int(message.text))
    await state.set_state(CharacterCreation.atk)
    await message.answer("⚔️ Шаг 4 из 7: Введите **Мин и Макс урон** через пробел (например: `15 25`):", parse_mode="Markdown")

@router.message(CharacterCreation.atk)
async def process_atk(message: Message, state: FSMContext):
    parts = message.text.split()
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        await message.answer("⚠️ Введите два числа через пробел, например: `10 20`")
        return
    min_a, max_a = int(parts[0]), int(parts[1])
    if min_a > max_a:
        min_a, max_a = max_a, min_a
    await state.update_data(atk_min=min_a, atk_max=max_a)
    await state.set_state(CharacterCreation.armor)
    await message.answer("🛡️ Шаг 5 из 7: Введите значение **Брони** (число, поглощающее урон, например: `3` или `0`):", parse_mode="Markdown")

@router.message(CharacterCreation.armor)
async def process_armor(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("⚠️ Введите числольное значение брони (например, 0 или 5):")
        return
    await state.update_data(armor=int(message.text))
    await state.set_state(CharacterCreation.crit)
    await message.answer("🎯 Шаг 6 из 7: Введите **Шанс критического удара %** (число от 0 до 50, например: `15`):", parse_mode="Markdown")

@router.message(CharacterCreation.crit)
async def process_crit(message: Message, state: FSMContext):
    if not message.text.isdigit() or not (0 <= int(message.text) <= 100):
        await message.answer("⚠️ Введите число от 0 до 100!")
        return
    await state.update_data(crit_chance=int(message.text))
    await state.set_state(CharacterCreation.skill)
    await message.answer("✨ Шаг 7 из 7: Введите **Название спецприема** и его бонусный урон через запятую (например: *Молния, 15*):", parse_mode="Markdown")

@router.message(CharacterCreation.skill)
async def process_skill(message: Message, state: FSMContext):
    text = message.text
    if "," in text:
        s_name, s_bonus = text.split(",", 1)
        s_name = s_name.strip()
        s_bonus = int(s_bonus.strip()) if s_bonus.strip().isdigit() else 10
    else:
        s_name = text.strip()
        s_bonus = 10

    data = await state.get_data()
    await state.clear()

    char_id = await db.create_character(
        user_id=message.from_user.id,
        name=data["name"],
        class_name=data["class_name"],
        hp=data["hp"],
        atk_min=data["atk_min"],
        atk_max=data["atk_max"],
        armor=data["armor"],
        crit_chance=data["crit_chance"],
        evasion=5, # По умолчанию 5%
        skill_name=s_name,
        skill_bonus=s_bonus
    )

    await message.answer(
        f"🎉 Персонаж **{data['name']}** ({data['class_name']}) успешно создан!\n"
        f"Вы можете выбрать его для дуэли или королевской битвы.",
        parse_mode="Markdown"
    )

@router.callback_query(F.data.startswith("view_char_"))
async def view_char_callback(callback: CallbackQuery):
    char_id = int(callback.data.split("_")[2])
    c = await db.get_character_by_id(char_id)
    if not c:
        await callback.answer("Персонаж не найден", show_alert=True)
        return

    info = (
        f"🎭 **Карточка персонажа:** {c['name']}\n"
        f"🏷️ Класс: {c['class_name']}\n"
        f"❤️ HP: {c['hp']}\n"
        f"⚔️ Атака: {c['atk_min']} - {c['atk_max']}\n"
        f"🛡️ Броня: {c['armor']}\n"
        f"🎯 Шанс Крита: {c['crit_chance']}%\n"
        f"💨 Уклонение: {c['evasion']}%\n"
        f"✨ Спецприём: {c['skill_name']} (Бонус: +{c['skill_bonus']})\n"
        f"📝 Описание: {c['description'] or 'Отсутствует'}"
    )
    await callback.message.edit_text(info, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("del_char_"))
async def delete_char_callback(callback: CallbackQuery):
    char_id = int(callback.data.split("_")[2])
    success = await db.delete_character(char_id, callback.from_user.id)
    if success:
        await callback.answer("🗑️ Персонаж успешно удален!", show_alert=True)
        await list_characters(callback.message)
    else:
        await callback.answer("❌ Не удалось удалить персонажа.", show_alert=True)
