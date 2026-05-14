import asyncio
import logging
import re
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import ReplyKeyboardBuilder

# === 1. КОНФИГУРАЦИЯ ===
TOKEN = 'ВАШ_ТЕЛЕГРАМ_ТОКЕН' 
MANAGER_USERNAME = '@Alena_home38' 

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# === 2. СОСТОЯНИЯ (FSM) ===
class BotStates(StatesGroup):
    MAIN = State()
    ABOUT = State()
    ORDER = State()
    ACTION = State()
    WAIT_CLAIM = State()
    WAIT_MEASURE = State()
    WAIT_ORDER = State()
    WAIT_CONTACT = State()

# === 3. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ И КЛАВИАТУРЫ ===
def extract_phone(text: str):
    clean_text = re.sub(r'[\s\-\(\)\+]', '', text)
    phone_match = re.search(r'\d{10,11}', clean_text)
    return phone_match.group(0) if phone_match else None

# Функция для быстрой генерации клавиатур
def make_keyboard(buttons: list, placeholder: str = "Выберите пункт меню..."):
    builder = ReplyKeyboardBuilder()
    for btn in buttons:
        builder.add(types.KeyboardButton(text=btn))
    # adjust(2) размещает кнопки по 2 в ряд (последняя может быть на всю ширину)
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, input_field_placeholder=placeholder)

# Тексты заголовков
TEXT_MAIN = "🏠 Главное меню. Выберите интересующий раздел:"
TEXT_ABOUT = "🏢 О компании. Выберите действие:"
TEXT_ORDER = "🛒 Что вас интересует?"
TEXT_ACTION = "⚙️ Выберите необходимое действие:"

# Списки кнопок для меню
BTNS_MAIN = ["🏢 О компании", "🛒 Хочу сделать заказ"]
BTNS_ABOUT = ["🌐 Наши соц. сети", "🖼 Примеры работ", "📞 Связь с нами", "🏠 В начало"]
BTNS_ORDER = ["🚪 Ворота", "🪟 Жалюзи", "🛡 Рольставни", "🏠 В начало"]
BTNS_ACTION = ["🔧 Нужен ремонт", "📏 Предварительный расчет", "📝 Заключить договор", "📞 Связаться со мной", "⭐️ Оставить отзыв", "🏠 В начало"]

# === 4. ОБРАБОТЧИКИ ХЕНДЛЕРЫ ===

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.set_state(BotStates.MAIN)
    await message.answer(TEXT_MAIN, reply_markup=make_keyboard(BTNS_MAIN))

# Главное меню
@dp.message(BotStates.MAIN)
async def process_main_menu(message: types.Message, state: FSMContext):
    text = message.text.strip()
    if text == "🏢 О компании":
        await state.set_state(BotStates.ABOUT)
        await message.answer(TEXT_ABOUT, reply_markup=make_keyboard(BTNS_ABOUT))
    elif text == "🛒 Хочу сделать заказ":
        await state.set_state(BotStates.ORDER)
        await message.answer(TEXT_ORDER, reply_markup=make_keyboard(BTNS_ORDER))

# Меню "О компании"
@dp.message(BotStates.ABOUT)
async def process_about_menu(message: types.Message, state: FSMContext):
    text = message.text.strip()
    if text == "🌐 Наши соц. сети":
        await message.answer("🌐 Соц. сети: Сайт — https://diasfera.ru\nВК — https://vk.com")
    elif text == "🖼 Примеры работ":
        await message.answer("🖼 Примеры наших работ доступны на сайте: https://diasfera.ru")
    elif text == "📞 Связь с нами":
        await message.answer(f"📞 Наш менеджер: {MANAGER_USERNAME}")
    elif text == "🏠 В начало":
        await state.set_state(BotStates.MAIN)
        await message.answer(TEXT_MAIN, reply_markup=make_keyboard(BTNS_MAIN))

# Меню выбора товара
@dp.message(BotStates.ORDER)
async def process_order_menu(message: types.Message, state: FSMContext):
    text = message.text.strip()
    product = None
    
    if text == "🚪 Ворота": product = "Ворота"
    elif text == "🪟 Жалюзи": product = "Жалюзи"
    elif text == "🛡 Рольставни": product = "Рольставни"
    elif text == "🏠 В начало":
        await state.set_state(BotStates.MAIN)
        await message.answer(TEXT_MAIN, reply_markup=make_keyboard(BTNS_MAIN))
        return

    if product:
        await state.update_data(product=product)
        await state.set_state(BotStates.ACTION)
        await message.answer(TEXT_ACTION, reply_markup=make_keyboard(BTNS_ACTION))

# Меню выбора действия
@dp.message(BotStates.ACTION)
async def process_action_menu(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    # Скрываем меню на время ввода текста (клавиатура уберется сама)
    remove_kb = types.ReplyKeyboardRemove()
    
    if text == "🔧 Нужен ремонт":
        await state.set_state(BotStates.WAIT_CLAIM)
        await message.answer("📝 Напишите ваш город и ваш номер телефона для связи:", reply_markup=remove_kb)
    elif text == "📏 Предварительный расчет":
        await state.set_state(BotStates.WAIT_MEASURE)
        await message.answer("📏 Напишите ваши данные (Имя, номер телефона, предварительные размеры):", reply_markup=remove_kb)
    elif text == "📝 Заключить договор":
        await state.set_state(BotStates.WAIT_ORDER)
        await message.answer("🛒 Опишите ситуацию и оставьте ваш номер телефона:", reply_markup=remove_kb)
    elif text == "📞 Связаться со мной":
        await state.set_state(BotStates.WAIT_CONTACT)
        await message.answer("Оставьте, пожалуйста, ваш номер телефона. Мы свяжемся с вами.", reply_markup=remove_kb)
    elif text == "⭐️ Оставить отзыв":
        await message.answer("Спасибо! Отзыв можно оставить на картах:\n📍 2ГИС: [ССЫЛКА]\n📍 Яндекс: [ССЫЛКА]")
    elif text == "🏠 В начало":
        await state.set_state(BotStates.MAIN)
        await message.answer(TEXT_MAIN, reply_markup=make_keyboard(BTNS_MAIN))

# Обработка ввода контактных данных
@dp.message(BotStates.WAIT_CLAIM)
@dp.message(BotStates.WAIT_MEASURE)
@dp.message(BotStates.WAIT_ORDER)
@dp.message(BotStates.WAIT_CONTACT)
async def process_contact_data(message: types.Message, state: FSMContext):
    text = message.text.strip()
    detected_phone = extract_phone(text)
    
    if not detected_phone:
        await message.answer("⚠️ Пожалуйста, напишите номер телефона в сообщении, чтобы мы могли вам перезвонить.")
        return 

    current_state = await state.get_state()
    types_map = {
        BotStates.WAIT_CLAIM.state: "НУЖЕН РЕМОНТ",
        BotStates.WAIT_MEASURE.state: "ОБМЕР / РАСЧЕТ",
        BotStates.WAIT_ORDER.state: "ДОГОВОР",
        BotStates.WAIT_CONTACT.state: "ЗАПРОС СВЯЗИ"
    }
    action_type = types_map.get(current_state, "НЕИЗВЕСТНО")
    
    user_data = await state.get_data()
    product = user_data.get("product", "Не указан")
    
    # Возвращаем клавиатуру главного меню при успешном завершении
    await message.answer("✅ Спасибо! Данные переданы менеджеру.", reply_markup=make_keyboard(BTNS_MAIN))
    
    user_mention = f"[{message.from_user.full_name}](tg://user?id={message.from_user.id})"
    
    report = (
        f"🔔 *{action_type}*\n"
        f"👤 Клиент: {user_mention}\n"
        f"📦 Товар: {product}\n"
        f"📞 Тел: {detected_phone}\n"
        f"📝 Данные: {text}\n"
    )
    
    try:
        await bot.send_message(chat_id=MANAGER_USERNAME, text=report, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Ошибка отправки менеджеру {MANAGER_USERNAME}: {e}")

    await state.set_state(BotStates.MAIN)

# === 5. ЗАПУСК БОТА ===
async def main():
    logging.info("Бот запущен.")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
