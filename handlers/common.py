"""Общие обработчики команд"""

from aiogram import Router, types, F
from aiogram.filters import Command
from keyboards import get_main_menu, get_auth_menu
from config import user_tokens

router = Router()


@router.message(Command("start"))
async def cmd_start(message: types.Message):
    """Команда /start"""
    user_id = message.from_user.id
    
    if user_id in user_tokens:
        await message.answer(
            f"С возвращением, {message.from_user.first_name}! 👋\n"
            "Выберите действие:",
            reply_markup=get_main_menu()
        )
    else:
        await message.answer(
            f"Привет, {message.from_user.first_name}! 👋\n\n"
            "🤖 Я бот для управления задачами по матрице Эйзенхауэра.\n\n"
            "📊 <b>Матрица Эйзенхауэра</b> помогает расставить приоритеты:\n"
            "🔴 Q1 - Срочно и Важно (делать немедленно)\n"
            "🟢 Q2 - Важно, не срочно (запланировать)\n"
            "🟠 Q3 - Срочно, не важно (делегировать)\n"
            "⚪ Q4 - Не срочно, не важно (отложить)\n\n"
            "Для начала работы авторизуйтесь:",
            parse_mode='HTML',
            reply_markup=get_auth_menu()
        )


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Команда /help"""
    help_text = """
🤖 <b>Справка по боту</b>

<b>Команды:</b>
/start - Начать работу
/help - Эта справка
/tasks - Мои задачи
/create - Создать задачу
/matrix - Матрица Эйзенхауэра
/stats - Статистика
/search - Поиск задач
/logout - Выйти

<b>Возможности:</b>
✅ Создание и управление задачами
📊 Автоматическое распределение по квадрантам
⏰ Отслеживание дедлайнов
📈 Подробная статистика
🔍 Поиск по задачам

<b>Матрица Эйзенхауэра:</b>
🔴 Q1 - Срочные и важные
🟢 Q2 - Важные, но не срочные
🟠 Q3 - Срочные, но не важные
⚪ Q4 - Не срочные и не важные
"""
    await message.answer(help_text, parse_mode='HTML')


@router.message(Command("logout"))
@router.message(F.text == "🚪 Выйти")
async def cmd_logout(message: types.Message):
    """Выход из аккаунта"""
    user_id = message.from_user.id
    
    if user_id in user_tokens:
        del user_tokens[user_id]
        await message.answer(
            "Вы вышли из аккаунта! 👋",
            reply_markup=get_auth_menu()
        )
    else:
        await message.answer(
            "Вы не авторизованы!",
            reply_markup=get_auth_menu()
        )


@router.message(F.text == "⚙️ Настройки")
async def settings_menu(message: types.Message):
    """Меню настроек"""
    user_id = message.from_user.id
    
    if user_id not in user_tokens:
        await message.answer("Сначала авторизуйтесь!", reply_markup=get_auth_menu())
        return
    
    from api_client import APIClient
    response, status = await APIClient.get_me(user_tokens[user_id])
    
    if status == 200:
        text = f"⚙️ <b>Настройки</b>\n\n"
        text += f"👤 Никнейм: <code>{response.get('nickname')}</code>\n"
        text += f"📧 Email: <code>{response.get('email')}</code>\n"
        text += f"🎭 Роль: {response.get('role')}\n"
        await message.answer(text, parse_mode='HTML')
    else:
        await message.answer("Ошибка получения данных профиля")
