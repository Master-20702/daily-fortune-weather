"""
天气数据提供器 — 基于和风天气 API
免费版每日 1000 次调用，绰绰有余
"""

import requests
from typing import Optional


QWEATHER_BASE = "https://devapi.qweather.com/v7"


def get_weather(api_key: str, location_id: str, city_name: str = "") -> dict:
    """
    获取指定城市的天气数据。

    Args:
        api_key: 和风天气 API Key
        location_id: 城市 Location ID
        city_name: 城市中文名

    Returns:
        天气数据字典
    """
    weather = {
        "city": city_name,
        "now": _get_now_weather(api_key, location_id),
        "daily": _get_daily_forecast(api_key, location_id),
        "air": _get_air_quality(api_key, location_id),
        "life_index": _get_life_index(api_key, location_id),
        "alerts": _get_weather_warning(api_key, location_id),
    }

    return weather


def _get_now_weather(api_key: str, location_id: str) -> dict:
    """获取实时天气"""
    try:
        resp = requests.get(
            f"{QWEATHER_BASE}/weather/now",
            params={"location": location_id, "key": api_key},
            timeout=10,
        )
        data = resp.json()
        if data.get("code") == "200":
            now = data["now"]
            return {
                "temp": now.get("temp", "--"),
                "feels_like": now.get("feelsLike", "--"),
                "text": now.get("text", "--"),
                "icon": now.get("icon", "100"),
                "wind_dir": now.get("windDir", "--"),
                "wind_scale": now.get("windScale", "--"),
                "humidity": now.get("humidity", "--"),
                "precip": now.get("precip", "0.0"),
                "vis": now.get("vis", "--"),
            }
    except Exception:
        pass
    return {}


def _get_daily_forecast(api_key: str, location_id: str) -> list:
    """获取 3 天天气预报"""
    try:
        resp = requests.get(
            f"{QWEATHER_BASE}/weather/3d",
            params={"location": location_id, "key": api_key},
            timeout=10,
        )
        data = resp.json()
        if data.get("code") == "200":
            forecast = []
            for day in data.get("daily", []):
                forecast.append({
                    "date": day.get("fxDate", ""),
                    "text_day": day.get("textDay", "--"),
                    "text_night": day.get("textNight", "--"),
                    "temp_min": day.get("tempMin", "--"),
                    "temp_max": day.get("tempMax", "--"),
                    "wind_dir_day": day.get("windDirDay", "--"),
                    "wind_scale_day": day.get("windScaleDay", "--"),
                    "humidity": day.get("humidity", "--"),
                    "precip": day.get("precip", "0.0"),
                    "uv_index": day.get("uvIndex", "--"),
                    "sunrise": day.get("sunrise", "--"),
                    "sunset": day.get("sunset", "--"),
                })
            return forecast
    except Exception:
        pass
    return []


def _get_air_quality(api_key: str, location_id: str) -> dict:
    """获取空气质量"""
    try:
        resp = requests.get(
            f"{QWEATHER_BASE}/air/now",
            params={"location": location_id, "key": api_key},
            timeout=10,
        )
        data = resp.json()
        if data.get("code") == "200":
            air = data["now"]
            return {
                "aqi": air.get("aqi", "--"),
                "level": air.get("level", "--"),
                "category": air.get("category", "--"),
                "primary": air.get("primary", "--"),
                "pm2p5": air.get("pm2p5", "--"),
                "pm10": air.get("pm10", "--"),
            }
    except Exception:
        pass
    return {}


def _get_life_index(api_key: str, location_id: str) -> list:
    """获取生活指数 (穿衣/洗车/运动/紫外线等)"""
    try:
        resp = requests.get(
            f"{QWEATHER_BASE}/indices/1d",
            params={"location": location_id, "key": api_key, "type": "1,2,3,5,8,9"},
            timeout=10,
        )
        data = resp.json()
        if data.get("code") == "200":
            indices = []
            for item in data.get("daily", []):
                indices.append({
                    "name": item.get("name", ""),
                    "category": item.get("category", ""),
                    "text": item.get("text", ""),
                })
            return indices
    except Exception:
        pass
    return []


def _get_weather_warning(api_key: str, location_id: str) -> list:
    """获取天气预警"""
    try:
        resp = requests.get(
            f"{QWEATHER_BASE}/warning/now",
            params={"location": location_id, "key": api_key},
            timeout=10,
        )
        data = resp.json()
        if data.get("code") == "200":
            warnings = []
            for w in data.get("warning", []):
                warnings.append({
                    "type": w.get("typeName", ""),
                    "level": w.get("severity", ""),
                    "text": w.get("text", ""),
                })
            return warnings
    except Exception:
        pass
    return []


def get_weather_icon(icon_code: str) -> str:
    """将和风天气图标代码转为 emoji"""
    icon_map = {
        "100": "☀️",  # 晴
        "101": "🌤️", "102": "⛅", "103": "🌥️", "104": "☁️",  # 多云
        "300": "🌦️", "301": "🌦️",  # 阵雨
        "302": "⛈️", "303": "⛈️", "304": "🌩️",  # 雷雨
        "305": "🌧️", "306": "🌧️", "307": "🌧️", "308": "🌧️", "309": "🌧️",  # 雨
        "310": "🌧️", "311": "🌧️", "312": "🌧️", "313": "🌧️", "314": "🌧️",
        "315": "🌧️", "316": "🌧️", "317": "🌧️",
        "400": "🌨️", "401": "🌨️", "402": "🌨️", "403": "🌨️",  # 雪
        "404": "🌨️", "405": "🌨️", "406": "🌨️", "407": "🌨️",
        "500": "🌫️", "501": "🌫️", "502": "🌫️",  # 雾霾
        "503": "💨", "504": "💨", "507": "💨", "508": "💨",
    }
    return icon_map.get(icon_code, "🌈")
