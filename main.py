import telebot

from extensions import CryptoConverter
from config import TOKEN, currencies


# основная функци
def main(bot: telebot.TeleBot):
# Аргументы функции:
# bot - Бот
# Возвращаемые значения:
# None


    # вывод информации о порядке работы с ботом
    @bot.message_handler(commands=['start', 'help'])
    def send_welcome(message: telebot.types.Message):

        mc = message.chat
        list_user_alias = [mc.username, mc.first_name, mc.last_name, "Товарищ"]
        user_alias = next(al for al in list_user_alias if al is not None )

        start_text = f"Добрый день,  {user_alias} ! \
        \nС помощью меня можно рассчитать сколько стоит одна валюта в другой валюте. \
Расчёт осуществляется с точностью до ВОСЬМИ знаков после НОЛЯ. \
        \nЧтобы увидеть список доступных для расчёта  валют введите /values \
        \nВыберите валюты из списка и введите их через пробел \
и также через пробел напишите число, для которого будет выполнен расчёт \
        \n\nШаблон: \
        \n<валюта> <валюта> <количество(число)> \
        \nПодробное описание шаблона: \
        \n<имя валюты, цену которой вы хотите узнать> \
        \n<имя валюты, в которой надо узнать цену первой валюты> <количество первой валюты>. \
        \n\nДля просмотра примеров запросов введите /examples \
        \nЕсли вы хотите снова увидеть эту информацию, то введите /start или /help \
        \nВы также можете нажать на все указанные выше ссылки на команды."
        
        
        bot.send_message(message.chat.id, start_text)

    
    # вывод информации о валютах, для которых возможно сделать расчёт конвертации
    @bot.message_handler(commands=['values'])
    def send_values(message: telebot.types.Message):   
        currencies_text = f"Для расчёта конвертации доступны следующие валюты:"
        # собираем строки из словаря валют
        for currency, curencies_code in currencies.items():
            currencies_text = "\n".join((currencies_text, f"{currency.title()} ({curencies_code})"))

        bot.send_message(message.chat.id, currencies_text)


    # вывод примеров выполннения запросов по команде /examples
    @bot.message_handler(commands=['examples'])
    def show_examples(message: telebot.types.Message):   
        examples_text = "Примеры ввода запросов для расчёта конвертации валют: \
        \nUSD EUR 10.5 \
        \nдоллар евро 10.5 \
        \nдоллар BTC 10000 \
        \nевро биткоин 45000.75 \
        \n\nОбщий шаблон: \
        \n<валюта> <валюта> <количество(число)> \
        \nПодробное описание шаблона: \
        \n<имя валюты, цену которой вы хотите узнать> \
        \n<имя валюты, в которой надо узнать цену первой валюты> <количество первой валюты>."

        bot.send_message(message.chat.id, examples_text)

    
    # функция для печати расчёта конвертации
    @bot.message_handler(content_types=['text', ])
    def convert(message: telebot.types.Message):

        # вызов класса со статической функцией, которая возвращает строку с расчётом
        bot_text = CryptoConverter.convert(bot, message)        

        # если строка строка с расчётом есть, то выводим её пользователю
        if bot_text:
            bot.send_message(message.chat.id, bot_text)






try:
    bot = telebot.TeleBot(TOKEN) # создание объекта бота

    main(bot)
   
    bot.polling(none_stop=True) # условие постоянной работы бота
except Exception as e:
    print(f"ОШИБКА ВЗАИМОДЕЙТСВИЯ С БОТОМ: {e}")  # технические ошибки только на консоль