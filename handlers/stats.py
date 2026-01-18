"""Обработчики статистики"""

from aiogram import Router, types, F
from aiogram.filters import Command
from api_client import APIClient
from config import user_tokens
from keyboards import get_auth_menu, get_stats_keyboard
from utils import format_stats, format_timing_stats

router = Router()


@router.message(Command("stats"))
@router.message(F.text == "📈 Статистика")
async def show_stats_menu(message: types.Message):
    """Меню статистики"""
    user_id = message.from_user.id
    
    if user_id not in user_tokens:
        await message.answer("Сначала авторизуйтесь!", reply_markup=get_auth_menu())
        return
    
    await message.answer(
        "📈 <b>Статистика</b>\n\nВыберите раздел:",
        parse_mode='HTML',
        reply_markup=get_stats_keyboard()
    )


@router.callback_query(F.data == "stats_general")
async def show_general_stats(callback: types.CallbackQuery):
    """Общая статистика"""
    user_id = callback.from_user.id
    
    response, status = await APIClient.get_stats(user_tokens[user_id])
    
    if status == 200:
        await callback.message.edit_text(
            format_stats(response),
            parse_mode='HTML',
            reply_markup=get_stats_keyboard()
        )
    else:
        await callback.answer("Ошибка загрузки", show_alert=True)


@router.callback_query(F.data == "stats_deadlines")
async def show_deadlines_stats(callback: types.CallbackQuery):
    """Статистика по дедлайнам"""
    user_id = callback.from_user.id
    
    response, status = await APIClient.get_deadlines_stats(user_tokens[user_id])
    
    if status == 200:
        if not response:
            text = "⏰ <b>Дедлайны</b>\n\nНет активных задач с дедлайнами"
        else:
            text = "⏰ <b>Ближайшие дедлайны</b>\n\n"
            for task in response[:5]:  # Топ 5
                days = task.get('days_until_deadline')
                if days is not None:
                    if days < 0:
                        status_emoji = "🔴"
                        status_text = f"Просрочено на {abs(days)} дн."
                    elif days == 0:
                        status_emoji = "⚠️"
                        status_text = "Дедлайн сегодня!"
                    else:
                        status_emoji = "📅"
                        status_text = f"Осталось {days} дн."
                    
                    text += f"{status_emoji} <b>{task['title']}</b>\n"
                    text += f"   {status_text}\n\n"
        
        await callback.message.edit_text(
            text,
            parse_mode='HTML',
            reply_markup=get_stats_keyboard()
        )
    else:
        await callback.answer("Ошибка загрузки", show_alert=True)


@router.callback_query(F.data == "stats_timing")
async def show_timing_stats(callback: types.CallbackQuery):
    """Статистика по срокам"""
    user_id = callback.from_user.id
    
    response, status = await APIClient.get_timing_stats(user_tokens[user_id])
    
    if status == 200:
        await callback.message.edit_text(
            format_timing_stats(response),
            parse_mode='HTML',
            reply_markup=get_stats_keyboard()
        )
    else:
        await callback.answer("Ошибка загрузки", show_alert=True)
