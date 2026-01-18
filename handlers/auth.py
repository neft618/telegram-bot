"""Обработчики авторизации"""

from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from states import AuthStates
from api_client import APIClient
from config import user_tokens
from keyboards import get_main_menu, get_auth_menu, get_cancel_keyboard

router = Router()


# ========== РЕГИСТРАЦИЯ ==========
@router.message(F.text == "📝 Регистрация")
async def register_start(message: types.Message, state: FSMContext):
    """Начало регистрации"""
    print(f"[DEBUG] Регистрация начата для пользователя {message.from_user.id}")
    await state.clear()
    await state.set_state(AuthStates.waiting_for_nickname)
    await state.update_data(is_registration=True)
    await message.answer(
        "📝 <b>Регистрация нового пользователя</b>\n\n"
        "Шаг 1/3: Придумайте никнейм (username):",
        parse_mode='HTML',
        reply_markup=get_cancel_keyboard()
    )


@router.message(AuthStates.waiting_for_nickname)
async def register_nickname(message: types.Message, state: FSMContext):
    """Получен никнейм"""
    if message.text == "🔙 Отмена":
        await cancel_handler(message, state)
        return
    
    nickname = message.text.strip()
    print(f"[DEBUG] Получен никнейм: {nickname}")
    
    if len(nickname) < 3:
        await message.answer("⚠️ Никнейм слишком короткий! Минимум 3 символа.")
        return
    
    await state.update_data(nickname=nickname)
    await state.set_state(AuthStates.waiting_for_email)
    await message.answer(
        f"✅ Никнейм: <code>{nickname}</code>\n\n"
        "Шаг 2/3: Введите ваш email:",
        parse_mode='HTML'
    )


@router.message(AuthStates.waiting_for_reg_password)
async def register_password(message: types.Message, state: FSMContext):
    """Получен пароль для регистрации"""
    if message.text == "🔙 Отмена":
        await cancel_handler(message, state)
        return
    
    password = message.text.strip()
    print(f"[DEBUG] Получен пароль, длина: {len(password)}")
    
    if len(password) < 6:
        await message.answer("⚠️ Пароль слишком короткий! Минимум 6 символов.")
        return
    
    data = await state.get_data()
    nickname = data.get('nickname')
    email = data.get('email')
    
    print(f"[DEBUG] Регистрация: nickname={nickname}, email={email}")
    
    # Удаляем сообщение с паролем
    try:
        await message.delete()
    except:
        pass
    
    msg = await message.answer("Регистрация... ⏳")
    response, status = await APIClient.register(nickname, email, password)
    
    print(f"[DEBUG] Ответ API: status={status}, response={response}")
    
    if status == 201:
        await msg.edit_text(
            "✅ <b>Регистрация успешна!</b>\n\n"
            f"👤 Никнейм: <code>{nickname}</code>\n"
            f"📧 Email: <code>{email}</code>\n\n"
            "Теперь войдите в систему используя ваш email и пароль.",
            parse_mode='HTML'
        )
        await state.clear()
        await message.answer(
            "Нажмите 🔑 Войти для авторизации:",
            reply_markup=get_auth_menu()
        )
    else:
        error = response.get('detail', 'Ошибка регистрации')
        
        if 'email' in str(error).lower():
            error_text = "📧 Пользователь с таким email уже существует!"
        elif 'nickname' in str(error).lower():
            error_text = "👤 Пользователь с таким никнеймом уже существует!"
        else:
            error_text = str(error)
        
        await msg.edit_text(f"❌ Ошибка регистрации:\n\n{error_text}")
        await state.clear()
        await message.answer("Попробуйте снова:", reply_markup=get_auth_menu())


# ========== ВХОД ==========
@router.message(F.text == "🔑 Войти")
async def login_start(message: types.Message, state: FSMContext):
    """Начало входа"""
    print(f"[DEBUG] Вход начат для пользователя {message.from_user.id}")
    await state.clear()
    await state.set_state(AuthStates.waiting_for_email)
    await state.update_data(is_registration=False)
    await message.answer(
        "🔑 <b>Вход в систему</b>\n\n"
        "Введите ваш email:",
        parse_mode='HTML',
        reply_markup=get_cancel_keyboard()
    )


@router.message(AuthStates.waiting_for_password)
async def login_password(message: types.Message, state: FSMContext):
    """Получен пароль для входа"""
    if message.text == "🔙 Отмена":
        await cancel_handler(message, state)
        return
    
    data = await state.get_data()
    email = data.get('email')
    password = message.text.strip()
    
    print(f"[DEBUG] Попытка входа: email={email}")
    
    # Удаляем сообщение с паролем
    try:
        await message.delete()
    except:
        pass
    
    msg = await message.answer("Авторизация... ⏳")
    response, status = await APIClient.login(email, password)
    
    print(f"[DEBUG] Ответ API: status={status}")
    
    if status == 200:
        user_tokens[message.from_user.id] = response['access_token']
        await msg.edit_text("✅ Вход выполнен успешно!")
        await message.answer(
            f"Добро пожаловать! 🎉\n\nВыберите действие:",
            reply_markup=get_main_menu()
        )
        await state.clear()
    else:
        error = response.get('detail', 'Неверный email или пароль')
        await msg.edit_text(f"❌ Ошибка входа:\n{error}")
        await state.clear()
        await message.answer("Попробуйте снова:", reply_markup=get_auth_menu())


# ========== ОБРАБОТКА EMAIL ==========
@router.message(AuthStates.waiting_for_email)
async def process_email(message: types.Message, state: FSMContext):
    """Обработка email (для входа и регистрации)"""
    if message.text == "�� Отмена":
        await cancel_handler(message, state)
        return
    
    email = message.text.strip()
    print(f"[DEBUG] Получен email: {email}")
    
    # Проверяем валидность email
    if '@' not in email or '.' not in email.split('@')[1]:
        await message.answer("⚠️ Введите корректный email адрес!")
        return
    
    data = await state.get_data()
    await state.update_data(email=email)
    
    # Проверяем, это вход или регистрация
    is_registration = data.get('is_registration', False)
    
    if is_registration:
        # Это РЕГИСТРАЦИЯ
        print("[DEBUG] Переход к вводу пароля (регистрация)")
        await state.set_state(AuthStates.waiting_for_reg_password)
        await message.answer(
            f"✅ Email: <code>{email}</code>\n\n"
            "Шаг 3/3: Придумайте пароль (минимум 6 символов):",
            parse_mode='HTML'
        )
    else:
        # Это ВХОД
        print("[DEBUG] Переход к вводу пароля (вход)")
        await state.set_state(AuthStates.waiting_for_password)
        await message.answer(
            f"✅ Email: <code>{email}</code>\n\n"
            "Введите пароль:",
            parse_mode='HTML'
        )


# ========== ОТМЕНА ==========
@router.message(F.text == "🔙 Отмена")
async def cancel_handler(message: types.Message, state: FSMContext):
    """Отмена текущего действия"""
    current_state = await state.get_state()
    await state.clear()
    
    print(f"[DEBUG] Отмена действия, состояние было: {current_state}")
    
    if message.from_user.id in user_tokens:
        await message.answer("❌ Действие отменено.", reply_markup=get_main_menu())
    else:
        await message.answer("❌ Действие отменено.", reply_markup=get_auth_menu())
