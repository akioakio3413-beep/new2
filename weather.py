import requests
from geopy.geocoders import Nominatim
from datetime import datetime, timedelta
import os

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather(city_name: str):
    # 地域名を自動で英語に変換
    geolocator = Nominatim(user_agent="weather_bot")
    location = geolocator.geocode(city_name)
    if not location:
        return f"{city_name} の位置情報が見つかりませんでした。"

    lat, lon = location.latitude, location.longitude

    # One Call API 2.5（無料プラン対応）
    url = "https://api.openweathermap.org/data/2.5/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "exclude": "minutely,alerts",
        "units": "metric",
        "appid": OPENWEATHER_API_KEY
    }

    res = requests.get(url, params=params)
    if res.status_code != 200:
        return f"天気情報の取得に失敗しました。ステータスコード: {res.status_code}"

    data = res.json()

    # 今日と明日の天気情報
    weather_msg = f"{city_name} の天気情報:\n"
    for i, day in enumerate(data["daily"][:2]):
        date = "今日" if i == 0 else "明日"
        temp_max = day["temp"]["max"]
        temp_min = day["temp"]["min"]
        desc = day["weather"][0]["description"]  # 英語の天気説明
        weather_msg += f"{date}の天気: {desc}, 最高: {temp_max}°C, 最低: {temp_min}°C\n"

    # 今日と明日の3時間ごとの降水確率
    weather_msg += "\n3時間ごとの降水確率:\n"
    now = datetime.utcnow() + timedelta(hours=9)  # JST
    hourly = data.get("hourly", [])

    # 今日と明日の0時〜21時まで3時間刻み
    for day_offset in range(2):
        date_label = "今日" if day_offset == 0 else "明日"
        weather_msg += f"\n{date_label}:\n"
        for h in range(0, 24, 3):
            idx = day_offset * 24 + h
            if idx < len(hourly):
                dt = datetime.utcfromtimestamp(hourly[idx]["dt"]) + timedelta(hours=9)  # JST
                pop = hourly[idx].get("pop", 0) * 100
                weather_msg += f"{dt.hour}時: {pop:.0f}%\n"

    return weather_msg
