"""
Telegram Bot для ToDo API
Использует aiogram 3.x
"""

import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Конфигурация
BOT_TOKEN = os.getenv('BOT_TOKEN')
API_BASE = os.getenv('API_BASE', 'http://localhost:8000/api/v3')

# Проверка токена
if not BOT_TOKEN:
    print("❌ Ошибка: BOT_TOKEN не найден!")
    print("\n📝 Инструкция:")
    print("1. Создайте файл .env в текущей папке")
    print("2. Получите токен у @BotFather в Telegram")
    print("3. Добавьте в .env:")
    print("   BOT_TOKEN=your_bot_token_here")
    print("   API_BASE=http://localhost:8000/api/v3")
    sys.exit(1)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Импортируем обработчики
try:
    from handlers import auth, tasks, stats, common
    logger.info("✅ Обработчики загружены")
except ImportError as e:
    logger.error(f"❌ Ошибка импорта обработчиков: {e}")
    logger.error("Убедитесь, что все файлы обработчиков созданы")
    sys.exit(1)


async def set_commands(bot: Bot):
    """Установка команд бота"""
    commands = [
        BotCommand(command="start", description="🚀 Начать работу"),
        BotCommand(command="help", description="❓ Справка"),
        BotCommand(command="tasks", description="📋 Мои задачи"),
        BotCommand(command="create", description="➕ Создать задачу"),
        BotCommand(command="matrix", description="📊 Матрица Эйзенхауэра"),
        BotCommand(command="stats", description="📈 Статистика"),
        BotCommand(command="search", description="🔍 Поиск"),
        BotCommand(command="logout", description="🚪 Выйти"),
    ]
    await bot.set_my_commands(commands)


async def main():
    """Запуск бота"""
    logger.info(f"🔧 Инициализация бота...")
    logger.info(f"🌐 API URL: {API_BASE}")
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # ВАЖНО: Порядок регистрации роутеров имеет значение!
    # Сначала регистрируем auth (содержит обработчики кнопок)
    dp.include_router(auth.router)
    dp.include_router(tasks.router)
    dp.include_router(stats.router)
    dp.include_router(common.router)
    
    logger.info("✅ Роутеры зарегистрированы")
    
    # Устанавливаем команды
    try:
        await set_commands(bot)
        logger.info("✅ Команды установлены")
    except Exception as e:
        logger.error(f"⚠️ Не удалось установить команды: {e}")
    
    logger.info("🚀 Бот запущен и готов к работе!")
    logger.info("Нажмите Ctrl+C для остановки")
    
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except KeyboardInterrupt:
        logger.info("⏹️ Остановка бота...")
    finally:
        await bot.session.close()
        logger.info("👋 Бот остановлен")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        sys.exit(1)
