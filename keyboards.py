"""Клавиатуры для бота"""

from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)


def get_main_menu():
    """Главное меню"""
    keyboard = [
        [KeyboardButton(text="📋 Мои задачи"), KeyboardButton(text="➕ Создать задачу")],
        [KeyboardButton(text="📊 Матрица"), KeyboardButton(text="📈 Статистика")],
        [KeyboardButton(text="🔍 Поиск"), KeyboardButton(text="⚙️ Настройки")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_auth_menu():
    """Меню авторизации"""
    keyboard = [
        [KeyboardButton(text="🔑 Войти"), KeyboardButton(text="📝 Регистрация")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_importance_keyboard():
    """Выбор важности задачи"""
    keyboard = [
        [KeyboardButton(text="⭐ Важная"), KeyboardButton(text="◽ Не важная")],
        [KeyboardButton(text="🔙 Отмена")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_deadline_keyboard():
    """Выбор дедлайна"""
    keyboard = [
        [KeyboardButton(text="🕐 Сегодня"), KeyboardButton(text="📅 Завтра")],
        [KeyboardButton(text="📆 Через неделю"), KeyboardButton(text="⏰ Указать дату")],
        [KeyboardButton(text="🚫 Без дедлайна"), KeyboardButton(text="🔙 Отмена")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_cancel_keyboard():
    """Кнопка отмены"""
    keyboard = [[KeyboardButton(text="🔙 Отмена")]]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_quadrant_keyboard():
    """Выбор квадранта"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔴 Q1", callback_data="quadrant_Q1"),
            InlineKeyboardButton(text="🟢 Q2", callback_data="quadrant_Q2")
        ],
        [
            InlineKeyboardButton(text="🟠 Q3", callback_data="quadrant_Q3"),
            InlineKeyboardButton(text="⚪ Q4", callback_data="quadrant_Q4")
        ],
        [InlineKeyboardButton(text="📋 Все задачи", callback_data="quadrant_all")]
    ])
    return keyboard


def get_task_actions_keyboard(task_id: int, completed: bool):
    """Действия с задачей"""
    buttons = []
    
    if not completed:
        buttons.append([InlineKeyboardButton(
            text="✅ Выполнена", 
            callback_data=f"complete_{task_id}"
        )])
    
    buttons.extend([
        [InlineKeyboardButton(text="✏️ Редактировать", callback_data=f"edit_{task_id}")],
        [InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_{task_id}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_tasks")]
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_stats_keyboard():
    """Меню статистики"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Общая", callback_data="stats_general")],
        [InlineKeyboardButton(text="⏰ Дедлайны", callback_data="stats_deadlines")],
        [InlineKeyboardButton(text="⏱️ Сроки", callback_data="stats_timing")],
    ])
    return keyboard


def get_task_list_keyboard(tasks: list):
    """Список задач с кнопками"""
    buttons = []
    for task in tasks[:10]:  # Максимум 10 задач
        emoji = "✅" if task.get('completed') else "⏳"
        quadrant_emoji = {"Q1": "🔴", "Q2": "🟢", "Q3": "🟠", "Q4": "⚪"}.get(task['quadrant'], '')
        text = f"{emoji} {quadrant_emoji} {task['title'][:30]}"
        buttons.append([InlineKeyboardButton(
            text=text,
            callback_data=f"task_{task['id']}"
        )])
    
    if len(tasks) > 10:
        buttons.append([InlineKeyboardButton(
            text=f"... и еще {len(tasks) - 10} задач",
            callback_data="show_more"
        )])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)
