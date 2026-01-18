"""Клиент для работы с ToDo API"""

import aiohttp
import logging
from config import API_BASE

logger = logging.getLogger(__name__)


class APIClient:
    """Клиент для взаимодействия с API"""
    
    @staticmethod
    async def _make_request(method: str, endpoint: str, token: str = None, **kwargs):
        """Базовый метод для выполнения запросов"""
        url = f"{API_BASE}{endpoint}"
        headers = {}
        
        if token:
            headers['Authorization'] = f'Bearer {token}'
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.request(method, url, headers=headers, **kwargs) as response:
                    if response.content_type == 'application/json':
                        return await response.json(), response.status
                    return await response.text(), response.status
            except Exception as e:
                logger.error(f"API request failed: {e}")
                return {"detail": str(e)}, 500
    
    # ========== Аутентификация ==========
    @staticmethod
    async def register(nickname: str, email: str, password: str):
        """Регистрация нового пользователя"""
        data = {"nickname": nickname, "email": email, "password": password}
        return await APIClient._make_request('POST', '/auth/register', json=data)
    
    @staticmethod
    async def login(email: str, password: str):
        """Вход пользователя"""
        data = {"username": email, "password": password}
        return await APIClient._make_request('POST', '/auth/login', data=data)
    
    @staticmethod
    async def get_me(token: str):
        """Получить информацию о текущем пользователе"""
        return await APIClient._make_request('GET', '/auth/me', token=token)
    
    # ========== Задачи ==========
    @staticmethod
    async def get_tasks(token: str, quadrant: str = None):
        """Получить список задач"""
        endpoint = f'/tasks/quadrant/{quadrant}' if quadrant else '/tasks/'
        return await APIClient._make_request('GET', endpoint, token=token)
    
    @staticmethod
    async def get_task(token: str, task_id: int):
        """Получить задачу по ID"""
        return await APIClient._make_request('GET', f'/tasks/{task_id}', token=token)
    
    @staticmethod
    async def create_task(token: str, title: str, description: str, 
                         is_important: bool, deadline_at: str = None):
        """Создать новую задачу"""
        data = {
            "title": title,
            "description": description,
            "is_important": is_important
        }
        if deadline_at:
            data["deadline_at"] = deadline_at
        
        return await APIClient._make_request('POST', '/tasks/', token=token, json=data)
    
    @staticmethod
    async def update_task(token: str, task_id: int, **updates):
        """Обновить задачу"""
        return await APIClient._make_request('PUT', f'/tasks/{task_id}', 
                                            token=token, json=updates)
    
    @staticmethod
    async def complete_task(token: str, task_id: int):
        """Отметить задачу выполненной"""
        return await APIClient._make_request('PATCH', f'/tasks/{task_id}/complete', token=token)
    
    @staticmethod
    async def delete_task(token: str, task_id: int):
        """Удалить задачу"""
        return await APIClient._make_request('DELETE', f'/tasks/{task_id}', token=token)
    
    @staticmethod
    async def search_tasks(token: str, query: str):
        """Поиск задач"""
        return await APIClient._make_request('GET', f'/tasks/search?q={query}', token=token)
    
    @staticmethod
    async def get_today_tasks(token: str):
        """Получить задачи на сегодня"""
        return await APIClient._make_request('GET', '/tasks/today', token=token)
    
    # ========== Статистика ==========
    @staticmethod
    async def get_stats(token: str):
        """Получить общую статистику"""
        return await APIClient._make_request('GET', '/stats/', token=token)
    
    @staticmethod
    async def get_deadlines_stats(token: str):
        """Получить статистику по дедлайнам"""
        return await APIClient._make_request('GET', '/stats/deadlines', token=token)
    
    @staticmethod
    async def get_timing_stats(token: str):
        """Получить статистику по срокам выполнения"""
        return await APIClient._make_request('GET', '/stats/timing', token=token)
