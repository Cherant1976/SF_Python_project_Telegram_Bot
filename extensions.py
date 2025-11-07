import requests
import json

from config import currencies


# класс для обработки поднятых исключений
class APIException(Exception):
    pass



# класс для проверки преданных в запросе от пользователя данных
class CheckInputData:
    def __check_right_currencies(currency: str) -> bool:
    # Аргументы функции:
    # code - строка соответсвующая значениям из словаря валют
    # Возвращаемые значения:
    # есть ли код валюты в словаре (bool)
        if currency in currencies.values():
            return True
        return False
        
    @staticmethod
    def check_messages(
        bot,# :  telebot.TeleBot
        message,# : telebot.types.Message, 
        message_words : list[str, str, float]) -> tuple[str, str, float] :
    # Аргументы функции:
    # bot - объект Бот
    # message - объект Сообщение Бота
    # message_words - список/массив, собранный из сообщен пользователя (разделение по пробелу)
    # Возвращаемые значения (в случае успешной проверки):
    # from_currency - код валюты, в которой делается расчёт
    # to_currency - код валюты, для которой делается расчёт
    # amount - количество валюты, для которой делается расчёт
        
        try:
            # проверка если пользовательввёл неверную команду
            if len(message_words) == 1 and message_words[0].startswith("/"):
                raise APIException("Такой команды нет")

            # проверка правильно ли заполнен текст запроса
            if len(message_words) != 3:
                raise APIException("Запрос составлен неверно")

            # если запрос заполнен правильно, то можно проверить правильность заполненных валют
            from_currency = message_words[0]
            to_currency = message_words[1]

            # для удобства если задано имя валюты, то оно сразу переводится в код валюты
            # если кода в словре нет, то он уже мог быть введён пользователем            
            from_currency = currencies[from_currency] if from_currency in currencies else from_currency
            to_currency = currencies[to_currency] if to_currency in currencies else to_currency

            # не захотел чуть усложнить и сделать цикл по message_words
            # если обе валюты введены неправильно
            if not CheckInputData.__check_right_currencies(from_currency) and \
            not CheckInputData.__check_right_currencies(to_currency):
                raise APIException(f"В запросе неверно указаны обе валюты {from_currency} {to_currency}")

            # проверка правильно ли введена валюта from_currency (код валюты)
            if not CheckInputData.__check_right_currencies(from_currency):
                raise APIException(f"В запросе неверно указана валюта {from_currency}")
            # проверка правильно ли введена валюта from_currency
            if not CheckInputData.__check_right_currencies(to_currency):
                raise APIException(f"В запросе неверно указана валюта {to_currency}")

            # проверка на одинаковый ввод валюты
            if from_currency == to_currency:
                raise APIException(f"Вы ввели две одинаковые валюты. Расчёт делать не нужно \U0001F642")

            try:
                # если amount не приводится к float значит не число, занчит вызываем исключение
                amount = float(message_words[2].replace(",", ".")) # замена если для деления разрядов поставят запятую
            except:
                raise APIException("Количество переводимой валюты должно быть числом без символов \
(в том числе, в начале или в конце числа)")

            
            return from_currency, to_currency, amount
        
        except Exception as e:
            help_text = "\nДля просмотра доступных валют введите /values \
            \nДля просмотра примеров запросов введите /examples"       
            bot.reply_to(message, e.__str__() + help_text)

        return None, None, None



# Как просили в задании          
class APIrequest:
    @staticmethod
    def  get_price(quote : str, base: str, amount: float) -> float:
    # Аргументы функции:
    # quote - имя валюты, цену в которой надо узнать
    # base - имя валюты, цену на которую надо узнать
    # amount - количество переводимой валюты
    # Возвращаемые значения:
    # price - стоимость валюты на основании, 
    # полученного через API словаря с корректировками и количеством, указанными в запросе ботуу
    
        # решил разбить запрос к API на составляющие
        ###
        url_price = 'https://min-api.cryptocompare.com/data/price?'
        url_fsym = "fsym="
        ulr_amp = "&"
        url_tsyms = "tsyms="
        ###

        r = requests.get(url_price + \
            url_fsym  + quote + \
            ulr_amp  + \
            url_tsyms + base
            )

        dict_request_get = json.loads(r.content) # преобразуем, полученные данные в словарь

                    
        # расчёт стоимости валюты на основании, 
        # полученного через API словаря с корректировками и количества, указанного в запросе ботуу
        price = dict_request_get[base] * amount
        return price

        

class CryptoConverter:
    # пользуясь тем, что ключи и им соответствующие значения уникальны
    def __curency_by_code(code: str) -> str:
    # Аргументы функции:
    # code - строка соответсвующая значениям из словаря валют
    # Возвращаемые значения:
    # currency_name - Ключ словаря валют (название валюты), соответствующее коду валюты
        currency_name = next(filter(lambda x: currencies[x] == code, currencies)).title()
        return currency_name


    # для правильного вывода нужно знать сколько значащих цифр после ноля в числе
    # надо учитывать особенности float (для целых чисел 5.0, 1e-05, 9.62e-06)
    def __right_round(number: float) -> str:
    # Аргументы функции:
    # number - число
    # Возвращаемые значения:
    # number_str - строка, соответствующая переданному функции, с точностью до 8 знака после ноля
    # но строка убирает незначащие 0 и строка отображает число с разделением тысяч пробелом 

        # превоначальное округление до 8 знака
        number = round(number, 8)

        # для привычного отображения с разделением разрядов через пробел
        number_str = '{0:_.8f}'.format(number).replace("_", " ") 
        
        # убираем лишние нули в конце
        while number_str[-1] == "0":
            number_str = number_str[:-1]

        # если после того как убраны все незначащие нули осталась только точка, 
        # то убираем её (число целое)    
        if number_str[-1] == ".": 
            number_str = number_str[:-1]

        return number_str

    
    @staticmethod
    def convert(bot,# :  telebot.TeleBot, 
                message,# : telebot.types.Message
                ) -> str:
    # Аргументы функции:
    # bot - объект Бот
    # message - объект Сообщение Бота
    # message_words - список/массив, собранный из сообщен пользователя (разделение по пробелу)
    # Возвращаемые значения:
    # тескт сообщения с расчётом - str



        # текст может быть в разных регистрах, поэтому сразу всё в верхний регистр
        message_words = message.text.upper().split() 

        # получаем проверенный коды валют (используются в запросе через API)
        # и количество валюты (используется в расчёте)
        from_currency, to_currency, amount = CheckInputData.check_messages(bot, message, message_words)

        # если получены все занчения, то можно формировать запрос через API        
        if all([from_currency, to_currency, amount]):          
            # сделал исключение на случай ошибки с API запросос
            try:
                total_sum = APIrequest.get_price(from_currency, to_currency, amount)
            except Exception as e:
                bot.reply_to(message, "Извините, есть временные сложности с выполнением расчёта.")
                print(f"Ошибка - {e}") # технические ошибки только на консоль


            try:
                # так как есть условие, что Расчёт осуществляется с точностью до нуля,
                # то итоговое значение иожет быть равно 0 (например, сколько BTC за 1 копейку)
                # в этом случае, просим пользователя задать другие параметры расчёта
                if round(total_sum, 8) == 0:
                    raise APIException("С заданной точностьью (8 знаков) получилось расчётное значение равное 0, \
задайте, пожалуйста, другие параметры расчёта")
            
                # формирование строки с расчётом конвертации
                bot_text = "За {0} {1} ({2}) надо заплатить {3} {4} ({5})".format(
                    CryptoConverter.__right_round(amount),
                    from_currency, 
                    CryptoConverter.__curency_by_code(from_currency), # вызов функции для отображения наименования валюты
                    CryptoConverter.__right_round(total_sum), 
                    to_currency, # вызов функции для отображения наименования валюты
                    CryptoConverter.__curency_by_code(to_currency)
                    )

                return bot_text

            except Exception as e:
                bot.reply_to(message, e)
              
