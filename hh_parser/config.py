EXCHANGE_RATE = {
	"₽": 1,
	"₸": 0.176499,
	"so'm": 0.00672076,
	"Br": 27.3831,
	"$": 80.6761,
	"€": 89.8167
}

UNKNOWN_CURRENCY = 'Такой валюты нет в справочнике'


# Параметры запроса
HEADERS = {
	'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Safari/537.36'
}
TIMEOUT = 2
MAX_RETRIES = 4
REQUEST_DELAY = 10
RETRY_DELAY = 10

URL = 'https://hh.ru/search/vacancy'
CARD_URL = 'https://hh.ru/vacancy/'

# Переменные ответа
LEN_OF_HTML = 1000
