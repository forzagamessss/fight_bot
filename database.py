import aiosqlite
from typing import List, Dict, Optional, Tuple
from config import DB_PATH

PRESETS = {
    "воин": {
        "name": "Рыцарь-Воин",
        "class_name": "Воин",
        "hp": 120,
        "atk_min": 12,
        "atk_max": 18,
        "armor": 4,
        "crit_chance": 15,
        "evasion": 5,
        "skill_name": "Мощный рубящий удар",
        "skill_bonus": 10,
        "description": "Стойкий боец в тяжелых доспехах."
    },
    "маг": {
        "name": "Магистр Огня",
        "class_name": "Маг",
        "hp": 85,
        "atk_min": 18,
        "atk_max": 28,
        "armor": 1,
        "crit_chance": 25,
        "evasion": 10,
        "skill_name": "Огненный Шар",
        "skill_bonus": 15,
        "description": "Повелитель стихий с разрушительной магией."
    },
    "разбойник": {
        "name": "Ловкий Убийца",
        "class_name": "Разбойник",
        "hp": 95,
        "atk_min": 14,
        "atk_max": 22,
        "armor": 2,
        "crit_chance": 35,
        "evasion": 25,
        "skill_name": "Удар из тени",
        "skill_bonus": 12,
        "description": "Мастер скрытности и молниеносных критических атак."
    },
    "паладин": {
        "name": "Святой Защитник",
        "class_name": "Паладин",
        "hp": 130,
        "atk_min": 10,
        "atk_max": 16,
        "armor": 6,
        "crit_chance": 10,
        "evasion": 5,
        "skill_name": "Святое Исцеление",
        "skill_bonus": 20, # Исцеление 20 HP
        "description": "Тяжелобронированный праведник с даром лечения."
    },
    "лучник": {
        "name": "Снайпер Леса",
        "class_name": "Лучник",
        "hp": 90,
        "atk_min": 15,
        "atk_max": 24,
        "armor": 2,
        "crit_chance": 25,
        "evasion": 15,
        "skill_name": "Выстрел в яблочко",
        "skill_bonus": 14,
        "description": "Меткий стрелок поражающий врагов издалека."
    }
}

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS characters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                hp INTEGER NOT NULL,
                atk_min INTEGER NOT NULL,
                atk_max INTEGER NOT NULL,
                armor INTEGER DEFAULT 0,
                crit_chance INTEGER DEFAULT 10,
                evasion INTEGER DEFAULT 5,
                skill_name TEXT DEFAULT 'Мощная атака',
                skill_bonus INTEGER DEFAULT 10,
                description TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def create_character(
    user_id: int,
    name: str,
    class_name: str,
    hp: int,
    atk_min: int,
    atk_max: int,
    armor: int = 0,
    crit_chance: int = 10,
    evasion: int = 5,
    skill_name: str = "Спецатака",
    skill_bonus: int = 10,
    description: str = ""
) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO characters (
                user_id, name, class_name, hp, atk_min, atk_max,
                armor, crit_chance, evasion, skill_name, skill_bonus, description
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, name, class_name, hp, atk_min, atk_max, armor, crit_chance, evasion, skill_name, skill_bonus, description))
        await db.commit()
        return cursor.lastrowid

async def get_user_characters(user_id: int) -> List[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM characters WHERE user_id = ? ORDER BY id DESC", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def get_character_by_id(char_id: int) -> Optional[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM characters WHERE id = ?", (char_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def delete_character(char_id: int, user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM characters WHERE id = ? AND user_id = ?", (char_id, user_id))
        await db.commit()
        return cursor.rowcount > 0

async def add_preset_character(user_id: int, preset_key: str) -> Optional[int]:
    if preset_key not in PRESETS:
        return None
    data = PRESETS[preset_key]
    return await create_character(
        user_id=user_id,
        name=data["name"],
        class_name=data["class_name"],
        hp=data["hp"],
        atk_min=data["atk_min"],
        atk_max=data["atk_max"],
        armor=data["armor"],
        crit_chance=data["crit_chance"],
        evasion=data["evasion"],
        skill_name=data["skill_name"],
        skill_bonus=data["skill_bonus"],
        description=data["description"]
    )
