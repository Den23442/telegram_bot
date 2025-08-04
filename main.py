import telebot
import sqlite3
from telebot import types
from dotenv import load_dotenv



user_applications = {}
def init_db():
    conn = sqlite3.connect('applications.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS applications
                     (user_id INTEGER, username TEXT, vacancy TEXT, message TEXT)''')
    conn.commit()
    conn.close()


init_db()


@bot.message_handler(commands=["start"])
def vakansii(message):
    markup = types.InlineKeyboardMarkup()
    programmiest = types.InlineKeyboardButton('Программист', callback_data='programmiest')
    operator = types.InlineKeyboardButton('Оператор', callback_data='operator')
    markup.add(programmiest, operator)
    bot.send_message(message.chat.id, '''Сообщение: Здравствуйте, на связи компания дуплекс. Мы ищем молодых и энергичных сотрудников!
Вакансии представлены кнопками ниже:''', reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def handle_buttons(call):
    markup_anketa = types.InlineKeyboardMarkup()
    anketa = types.InlineKeyboardButton('Заполнить анкету', callback_data='anketa')
    markup_anketa.add(anketa)

    if call.data == 'programmiest':
        bot.send_message(call.message.chat.id, """Условия работы:
- Оформление в соответствии с ТК РФ
- Оплата сдельная
- Профессиональное обучение и сертификация за счет компании
- График работы: 5/2 с 8:00 до 17:00
Осталось 2 вакансии""", reply_markup=markup_anketa)
        user_applications[call.from_user.id] = {'vacancy': 'Программист'}

    elif call.data == 'operator':
        bot.send_message(call.message.chat.id, """Условия:
- Оформление в соответствии с ТК РФ
- Оплата почасовая
- Профессиональное обучение и сертификация за счет компании
- График работы свободный
Осталось 9 вакансий""", reply_markup=markup_anketa)
        user_applications[call.from_user.id] = {'vacancy': 'Оператор'}

    elif call.data == 'anketa':
        msg = bot.send_message(call.message.chat.id, '''Напишите сопроводительное письмо, :''')
        bot.register_next_step_handler(msg, process_letter_step)

    elif call.data == 'replace':
        msg = bot.send_message(call.message.chat.id, 'Напишите сопроводительное письмо заново:')
        bot.register_next_step_handler(msg, process_letter_step)


def process_letter_step(message):
    if message.from_user.id not in user_applications:
        user_applications[message.from_user.id] = {}

    user_applications[message.from_user.id]['text'] = message.text
    user_applications[message.from_user.id]['username'] = message.from_user.username

    markup_send = types.InlineKeyboardMarkup()
    anket_repl = types.InlineKeyboardButton('Заполнить заново', callback_data='replace')
    to_send = types.InlineKeyboardButton('Отправить анкету', callback_data='otpravka')
    markup_send.add(to_send, anket_repl)

    bot.reply_to(message, f"Ваше сопроводительное письмо:\n\n{message.text}", reply_markup=markup_send)


@bot.callback_query_handler(func=lambda call: call.data == 'otpravka')
def send_to_channel(call):
    if call.from_user.id in user_applications:
        application = user_applications[call.from_user.id]
        conn = sqlite3.connect('applications.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO applications VALUES (?, ?, ?, ?)",
                       (call.from_user.id,
                        call.from_user.username,
                        application.get('vacancy', 'не указана'),
                        application.get('text', 'не указано')))
        conn.commit()
        conn.close()
        username = call.from_user.username or "не указан"
        message_text = f""" Новая анкета на вакансию {application.get('vacancy', 'не указана')}

Пользователь: @{username}
ID: {call.from_user.id}
Сопроводительное письмо:
{application.get('text', 'не указано')}"""

        try:
            bot.send_message(CHANNEL_ID, message_text)
            bot.answer_callback_query(call.id, "✅ Анкета успешно отправлена!")
        except Exception as e:
            bot.answer_callback_query(call.id, f"❌ Ошибка отправки: {str(e)}")


if __name__ == '__main__':
    print("Бот запущен...")
    bot.polling()