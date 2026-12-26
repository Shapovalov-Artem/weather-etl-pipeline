# Города, по которым собираем погоду
CITIES = [
    {"name": "Москва", "latitude": 55.75, "longitude": 37.62},
    {"name": "Санкт-Петербург", "latitude": 59.94, "longitude": 30.31},
    {"name": "Казань", "latitude": 55.79, "longitude": 49.12},
]

API_URL = "https://api.open-meteo.com/v1/forecast"

# Пороги риска для отгрузки. Это учебные допущения, а не правила какой-либо компании.
FROST_C = -20        # мороз: температура не выше, °C
PRECIPITATION_MM = 10  # осадки за сутки не меньше, мм
WIND_KMH = 40        # ветер не меньше, км/ч
