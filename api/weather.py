"""
高德天气 API 封装
文档: https://lbs.amap.com/api/webservice/guide/api/weatherinfo
"""
import httpx
from config import GAODE_API_KEY, GAODE_CITY_CODE

BASE_URL = "https://restapi.amap.com/v3/weather/weatherInfo"


def get_live_weather(city: str = GAODE_CITY_CODE) -> dict:
    """获取实时天气"""
    params = {
        "key": GAODE_API_KEY,
        "city": city,
        "extensions": "base",
    }
    resp = httpx.get(BASE_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data["status"] != "1":
        return {"error": data.get("info", "天气查询失败")}
    live = data["lives"][0]
    return {
        "city": live["city"],
        "weather": live["weather"],
        "temperature": f"{live['temperature']}°C",
        "wind_direction": live["winddirection"],
        "wind_power": live["windpower"],
        "humidity": f"{live['humidity']}%",
        "report_time": live["reporttime"],
    }


def get_forecast_weather(city: str = GAODE_CITY_CODE) -> dict:
    """获取未来3天天气预报"""
    params = {
        "key": GAODE_API_KEY,
        "city": city,
        "extensions": "all",
    }
    resp = httpx.get(BASE_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data["status"] != "1":
        return {"error": data.get("info", "天气预报查询失败")}
    forecasts = data["forecasts"][0]["casts"]
    result = []
    for day in forecasts:
        result.append({
            "date": day["date"],
            "week": day["week"],
            "day_weather": day["dayweather"],
            "night_weather": day["nightweather"],
            "day_temp": f"{day['daytemp']}°C",
            "night_temp": f"{day['nighttemp']}°C",
            "day_wind": day["daywind"],
            "night_wind": day["nightwind"],
        })
    return {"city": data["forecasts"][0]["city"], "forecasts": result}


def get_weather_for_agent(city: str = GAODE_CITY_CODE) -> dict:
    """供 Agent 调用的综合天气查询，同时返回实况+预报"""
    live = get_live_weather(city)
    forecast = get_forecast_weather(city)
    return {"live": live, "forecast": forecast}
