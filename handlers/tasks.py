"""Обработчики задач"""

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from states import TaskStates
from api_client import APIClient
from config import user_tokens
from keyboards import (
    get_main_menu, get_auth_menu, get_importance_keyboard,
    get_deadline_keyboard, get_quadrant_keyboard, 
    get_task_actions_keyboard, get_task_list_keyboard, get_cancel_keyboard
)
from utils import format_task, parse_deadline

router = Router()


@router.message(Command("tasks"))
@router.message(F.text == "📋 Мои задачи")
async def show_tasks(message: types.Message):
    """Показать все задачи"""
    user_id = message.from_user.id
    
    if user_id not in user_tokens:
        await message.answer("Сначала авторизуйтесь!", reply_markup=get_auth_menu())
        return
    
    response, status = await APIClient.get_tasks(user_tokens[user_id])
    
    if status == 200:
        if not response:
            await message.answer(
                "У вас пока нет задач! 📭\n"
                "Создайте первую задачу с помощью кнопки ➕ Создать задачу"
            )
        else:
            await message.answer(
                f"📋 Найдено задач: {len(response)}\n"
                "Выберите задачу:",
                reply_markup=get_task_list_keyboard(response)
            )
    else:
        await message.answer("❌ Ошибка получения задач")


@router.message(Command("matrix"))
@router.message(F.text == "📊 Матрица")
async def show_matrix(message: types.Message):
    """Показать матрицу Эйзенхауэра"""
    user_id = message.from_user.id
    
    if user_id not in user_tokens:
        await message.answer("Сначала авторизуйтесь!", reply_markup=get_auth_menu())
        return
    
    await message.answer(
        "📊 <b>Матрица Эйзенхауэра</b>\n\n"
        "Выберите квадрант для просмотра задач:",
        parse_mode='HTML',
        reply_markup=get_quadrant_keyboard()
    )


@router.callback_query(F.data.startswith("quadrant_"))
async def show_quadrant_tasks(callback: types.CallbackQuery):
    """Показать задачи квадранта"""
    user_id = callback.from_user.id
    quadrant = callback.data.split("_")[1]
    
    if quadrant == "all":
        response, status = await APIClient.get_tasks(user_tokens[user_id])
        title = "Все задачи"
    else:
        response, status = await APIClient.get_tasks(user_tokens[user_id], quadrant)
        quadrant_names = {
            'Q1': '🔴 Срочно и Важно',
            'Q2': '🟢 Важно',
            'Q3': '🟠 Срочно',
            'Q4': '⚪ Обычное'
        }
        title = quadrant_names.get(quadrant, quadrant)
    
    if status == 200:
        if not response:
            await callback.message.edit_text(
                f"{title}\n\nЗадач нет! 📭",
                reply_markup=get_quadrant_keyboard()
            )
        else:
            await callback.message.edit_text(
                f"{title}\nНайдено: {len(response)}",
                reply_markup=get_task_list_keyboard(response)
            )
    else:
        await callback.answer("Ошибка загрузки задач", show_alert=True)


@router.callback_query(F.data.startswith("task_"))
async def show_task_detail(callback: types.CallbackQuery):
    """Показать детали задачи"""
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[1])
    
    response, status = await APIClient.get_task(user_tokens[user_id], task_id)
    
    if status == 200:
        await callback.message.edit_text(
            format_task(response),
            parse_mode='HTML',
            reply_markup=get_task_actions_keyboard(task_id, response.get('completed', False))
        )
    else:
        await callback.answer("Задача не найдена", show_alert=True)


@router.message(Command("create"))
@router.message(F.text == "➕ Создать задачу")
async def create_task_start(message: types.Message, state: FSMContext):
    """Начало создания задачи"""
    user_id = message.from_user.id
    
    if user_id not in user_tokens:
        await message.answer("Сначала авторизуйтесь!", reply_markup=get_auth_menu())
        return
    
    await state.set_state(TaskStates.waiting_for_title)
    await message.answer(
        "Введите название задачи:",
        reply_markup=get_cancel_keyboard()
    )


@router.message(TaskStates.waiting_for_title, F.text != "🔙 Отмена")
async def create_task_title(message: types.Message, state: FSMContext):
    """Получено название"""
    if len(message.text) < 3:
        await message.answer("⚠️ Название слишком короткое! Минимум 3 символа.")
        return
    
    await state.update_data(title=message.text)
    await state.set_state(TaskStates.waiting_for_description)
    await message.answer(
        "Введите описание задачи\n(или отправьте - для пропуска):"
    )


@router.message(TaskStates.waiting_for_description)
async def create_task_description(message: types.Message, state: FSMContext):
    """Получено описание"""
    description = None if message.text == "-" else message.text
    await state.update_data(description=description)
    await state.set_state(TaskStates.waiting_for_importance)
    await message.answer(
        "Это важная задача?",
        reply_markup=get_importance_keyboard()
    )


@router.message(TaskStates.waiting_for_importance, F.text.in_(["⭐ Важная", "◽ Не важная"]))
async def create_task_importance(message: types.Message, state: FSMContext):
    """Получена важность"""
    is_important = message.text == "⭐ Важная"
    await state.update_data(is_important=is_important)
    await state.set_state(TaskStates.waiting_for_deadline)
    await message.answer(
        "Укажите дедлайн:",
        reply_markup=get_deadline_keyboard()
    )


@router.message(TaskStates.waiting_for_deadline)
async def create_task_deadline(message: types.Message, state: FSMContext):
    """Получен дедлайн"""
    deadline = parse_deadline(message.text)
    
    if deadline is None and message.text not in ["🚫 Без дедлайна", "🔙 Отмена"]:
        if message.text == "⏰ Указать дату":
            await message.answer(
                "Введите дату в формате:\n"
                "ДД.ММ.ГГГГ или ДД.ММ.ГГГГ ЧЧ:ММ\n"
                "Например: 25.01.2026 или 25.01.2026 15:30"
            )
            return
        # Попытка парсинга пользовательской даты
        deadline = parse_deadline(message.text)
        if deadline is None:
            await message.answer("⚠️ Неверный формат даты! Попробуйте снова.")
            return
    
    data = await state.get_data()
    
    msg = await message.answer("Создаю задачу... ⏳", reply_markup=get_main_menu())
    
    response, status = await APIClient.create_task(
        user_tokens[message.from_user.id],
        data['title'],
        data.get('description', ''),
        data['is_important'],
        deadline
    )
    
    if status == 201:
        await msg.edit_text(
            "✅ Задача создана!\n\n" + format_task(response),
            parse_mode='HTML'
        )
    else:
        error = response.get('detail', 'Ошибка создания')
        await msg.edit_text(f"❌ {error}")
    
    await state.clear()


@router.callback_query(F.data.startswith("complete_"))
async def complete_task(callback: types.CallbackQuery):
    """Отметить задачу выполненной"""
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[1])
    
    response, status = await APIClient.complete_task(user_tokens[user_id], task_id)
    
    if status == 200:
        await callback.answer("✅ Задача выполнена!", show_alert=True)
        # Обновляем отображение задачи
        response, status = await APIClient.get_task(user_tokens[user_id], task_id)
        if status == 200:
            await callback.message.edit_text(
                format_task(response),
                parse_mode='HTML',
                reply_markup=get_task_actions_keyboard(task_id, True)
            )
    else:
        await callback.answer("Ошибка", show_alert=True)


@router.callback_query(F.data.startswith("delete_"))
async def delete_task(callback: types.CallbackQuery):
    """Удалить задачу"""
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[1])
    
    response, status = await APIClient.delete_task(user_tokens[user_id], task_id)
    
    if status == 200:
        await callback.message.edit_text("🗑️ Задача удалена!")
        await callback.answer("Удалено", show_alert=False)
    else:
        await callback.answer("Ошибка удаления", show_alert=True)


@router.message(Command("search"))
@router.message(F.text == "🔍 Поиск")
async def search_start(message: types.Message, state: FSMContext):
    """Начать поиск"""
    user_id = message.from_user.id
    
    if user_id not in user_tokens:
        await message.answer("Сначала авторизуйтесь!", reply_markup=get_auth_menu())
        return
    
    await state.set_state(TaskStates.searching)
    await message.answer(
        "Введите поисковый запрос:",
        reply_markup=get_cancel_keyboard()
    )


@router.message(TaskStates.searching, F.text != "🔙 Отмена")
async def search_tasks(message: types.Message, state: FSMContext):
    """Выполнить поиск"""
    query = message.text
    
    if len(query) < 2:
        await message.answer("⚠️ Запрос слишком короткий! Минимум 2 символа.")
        return
    
    response, status = await APIClient.search_tasks(user_tokens[message.from_user.id], query)
    
    if status == 200:
        if not response:
            await message.answer(
                f"По запросу «{query}» ничего не найдено 🔍",
                reply_markup=get_main_menu()
            )
        else:
            await message.answer(
                f"Найдено задач: {len(response)}",
                reply_markup=get_task_list_keyboard(response)
            )
    else:
        await message.answer("❌ Ошибка поиска", reply_markup=get_main_menu())
    
    await state.clear()


@router.callback_query(F.data == "back_to_tasks")
async def back_to_tasks(callback: types.CallbackQuery):
    """Вернуться к списку задач"""
    await callback.message.edit_text(
        "📊 Матрица Эйзенхауэра\n\n"
        "Выберите квадрант:",
        reply_markup=get_quadrant_keyboard()
    )
