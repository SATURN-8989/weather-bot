import time
import telebot
from pyowm import OWM
from pyowm.utils.config import get_default_config

TOKEN = "8602142900:AAHZ1X4H0bzoKz2bP3L3ZrjEJnikYjlYt30".strip()
KEY = "0e42e893177c43d50163023cd17105f3"

bot = telebot.TeleBot(TOKEN)

# Глобальный словарь, чтобы бот временно помнил выбор языка для каждого пользователя
user_languages = {}

# Функция для настройки OWM под нужный язык
def get_weather_manager(lang):
    config_dict = get_default_config()
    config_dict['language'] = lang
    owm = OWM(KEY, config_dict)
    return owm.weather_manager()

@bot.message_handler(commands=['start', 'language'])
def set_language_command(m):
    # Создаем удобные кнопки внизу экрана
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    btn_ru = telebot.types.KeyboardButton("🇷🇺 Русский")
    btn_en = telebot.types.KeyboardButton("🇬🇧 English")
    markup.add(btn_ru, btn_en)
    
    bot.send_message(
        m.chat.id, 
        "Выберите язык интерфейса / Select your language:", 
        reply_markup=markup
    )

@bot.message_handler(content_types=['text'])
def handle_text(m):
    text = m.text.strip()
    user_id = m.chat.id

    # Если пользователь нажал на кнопку переключения языка
    if text == "🇷🇺 Русский":
        user_languages[user_id] = 'ru'
        bot.send_message(user_id, "Язык изменен на русский! 🇷🇺\nНапишите название города.", reply_markup=telebot.types.ReplyKeyboardRemove())
        return
    elif text == "🇬🇧 English":
        user_languages[user_id] = 'en'
        bot.send_message(user_id, "Language changed to English! 🇬🇧\nType the name of a city.", reply_markup=telebot.types.KeyboardRemove())
        return

    # Получаем язык пользователя (по умолчанию ставим русский 'ru')
    current_lang = user_languages.get(user_id, 'ru')
    mgr = get_weather_manager(current_lang)

    try:
        observation = mgr.weather_at_place(text)
        w = observation.weather
        
        temp = w.temperature(unit='celsius')['temp']
        feels = w.temperature(unit='celsius')['feels_like']
        desc = w.detailed_status
        wind = w.wind()['speed']
        
        if current_lang == 'ru':
            bot.send_message(
                user_id, 
                f"🌍 *Город:* {text.capitalize()}\n"
                f"✨ *Сейчас:* {desc}\n"
                f"🌡️ *Температура:* {round(temp)}°C (ощущается как {round(feels)}°C)\n"
                f"💨 *Ветер:* {wind} м/с",
                parse_mode="Markdown"
            )
        else:
            bot.send_message(
                user_id, 
                f"🌍 *City:* {text.capitalize()}\n"
                f"✨ *Condition:* {desc}\n"
                f"🌡️ *Temperature:* {round(temp)}°C (feels like {round(feels)}°C)\n"
                f"💨 *Wind:* {wind} m/s",
                parse_mode="Markdown"
            )
            
    except Exception as e:
        if current_lang == 'ru':
            bot.send_message(user_id, "❌ Город не найден! Проверьте правильность написания.")
        else:
            bot.send_message(user_id, "❌ City not found! Please check the spelling.")

# Твой фирменный бессмертный цикл
print("Бот с поддержкой языков запущен...")
while True:
    try:
        bot.polling(none_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"Сбой сети на сервере, перезапуск через 5 секунд...")
        time.sleep(5)
