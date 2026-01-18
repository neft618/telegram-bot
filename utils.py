"""Вспомогательные функции"""

from datetime import datetime, timedelta


def format_task(task: dict) -> str:
    """Форматирование задачи для отображения"""
    quadrant_icons = {
        'Q1': '🔴 Срочно/Важно',
        'Q2': '🟢 Важно',
        'Q3': '🟠 Срочно',
        'Q4': '⚪ Обычное'
    }
    
    status = "✅ Выполнена" if task.get('completed') else "⏳ В работе"
    importance = "⭐ Важная" if task.get('is_important') else "◽ Обычная"
    
    text = f"<b>{task.get('title')}</b>\n\n"
    text += f"🆔 ID: <code>{task.get('id')}</code>\n"
    text += f"📌 Статус: {status}\n"
    text += f"💎 Важность: {importance}\n"
    
    if task.get('description'):
        text += f"📝 Описание: {task.get('description')}\n"
    
    if task.get('deadline_at'):
        deadline = task.get('deadline_at')
        text += f"📅 Дедлайн: {deadline[:16]}\n"
        
        if task.get('days_to_deadline') is not None:
            days = task.get('days_to_deadline')
            if days < 0:
                text += f"⚠️ <b>Просрочено на {abs(days)} дн.</b>\n"
            elif days == 0:
                text += "⚠️ <b>Дедлайн сегодня!</b>\n"
            else:
                text += f"⏰ Осталось {days} дн.\n"
    
    text += f"\n{quadrant_icons.get(task.get('quadrant'), '')} ({task.get('quadrant')})"
    
    if task.get('created_at'):
        created = task.get('created_at')[:10]
        text += f"\n🕐 Создана: {created}"
    
    return text


def parse_deadline(text: str) -> str:
    """Парсинг дедлайна из текста"""
    now = datetime.now()
    
    if text == "🕐 Сегодня":
        deadline = now.replace(hour=23, minute=59, second=59)
    elif text == "📅 Завтра":
        deadline = now + timedelta(days=1)
        deadline = deadline.replace(hour=23, minute=59, second=59)
    elif text == "📆 Через неделю":
        deadline = now + timedelta(days=7)
        deadline = deadline.replace(hour=23, minute=59, second=59)
    elif text == "🚫 Без дедлайна":
        return None
    else:
        # Попытка распарсить формат ДД.ММ.ГГГГ или ДД.ММ.ГГГГ ЧЧ:ММ
        try:
            deadline = datetime.strptime(text, "%d.%m.%Y %H:%M")
        except ValueError:
            try:
                deadline = datetime.strptime(text, "%d.%m.%Y")
                deadline = deadline.replace(hour=23, minute=59, second=59)
            except ValueError:
                return None
    
    return deadline.isoformat()


def format_stats(stats: dict) -> str:
    """Форматирование общей статистики"""
    text = "📊 <b>Общая статистика</b>\n\n"
    text += f"📋 Всего задач: <b>{stats.get('total_tasks', 0)}</b>\n\n"
    
    text += "<b>По квадрантам:</b>\n"
    by_quad = stats.get('by_quadrant', {})
    text += f"🔴 Q1 (Срочно/Важно): {by_quad.get('Q1', 0)}\n"
    text += f"🟢 Q2 (Важно): {by_quad.get('Q2', 0)}\n"
    text += f"🟠 Q3 (Срочно): {by_quad.get('Q3', 0)}\n"
    text += f"⚪ Q4 (Обычное): {by_quad.get('Q4', 0)}\n\n"
    
    text += "<b>По статусу:</b>\n"
    by_status = stats.get('by_status', {})
    text += f"✅ Выполнено: {by_status.get('completed', 0)}\n"
    text += f"⏳ В работе: {by_status.get('pending', 0)}\n"
    
    return text


def format_timing_stats(stats: dict) -> str:
    """Форматирование статистики по срокам"""
    text = "⏱️ <b>Статистика по срокам</b>\n\n"
    text += "<b>Выполненные задачи:</b>\n"
    text += f"✅ В срок: {stats.get('completed_on_time', 0)}\n"
    text += f"⚠️ С опозданием: {stats.get('completed_late', 0)}\n\n"
    text += "<b>Текущие задачи:</b>\n"
    text += f"📅 По плану: {stats.get('on_plan_pending', 0)}\n"
    text += f"🔴 Просрочено: {stats.get('overtime_pending', 0)}\n"
    return text
