"""Конфигурация бота"""

import os
from dotenv import load_dotenv

load_dotenv()

# Настройки бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
API_BASE = os.getenv('API_BASE', 'http://localhost:8000/api/v3')

# Хранилище токенов пользователей (в продакшене использовать Redis)
user_tokens = {}
