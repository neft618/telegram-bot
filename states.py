"""Состояния для FSM (Finite State Machine)"""

from aiogram.fsm.state import State, StatesGroup


class AuthStates(StatesGroup):
    """Состояния для авторизации"""
    waiting_for_email = State()
    waiting_for_password = State()
    waiting_for_nickname = State()
    waiting_for_reg_password = State()


class TaskStates(StatesGroup):
    """Состояния для работы с задачами"""
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_importance = State()
    waiting_for_deadline = State()
    
    editing_task_id = State()
    editing_field = State()
    editing_value = State()
    
    searching = State()
