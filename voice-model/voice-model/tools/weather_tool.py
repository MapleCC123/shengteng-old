"""
天气查询工具
使用高德地图 API 查询天气信息
"""

import requests
import json


# 高德地图 API Key（需要申请）
# 申请地址：https://console.amap.com/dev/key/app
AMAP_API_KEY = "3ce944e92282e544ae526da1df247b7a"

# API 端点
AMAP_WEATHER_API = "https://restapi.amap.com/v3/weather/weatherInfo"
AMAP_IP_LOCATION_API = "https://restapi.amap.com/v3/ip"
AMAP_GEOCODE_API = "https://restapi.amap.com/v3/geocode/geo"


def get_current_city():
    """
    通过 IP 定位获取当前城市
    
    Returns:
        str: 城市 adcode（如 "110000" 代表北京）
        None: 获取失败
    """
    try:
        print("📍 正在定位当前城市...")
        
        params = {
            "key": AMAP_API_KEY
        }
        
        response = requests.get(AMAP_IP_LOCATION_API, params=params, timeout=5)
        data = response.json()
        
        if data.get("status") == "1" and data.get("adcode"):
            city = data.get("city", "未知")
            adcode = data.get("adcode")
            province = data.get("province", "")
            
            # 如果是直辖市，city 可能是数组
            if isinstance(city, list):
                city = city[0] if city else province
            
            print(f"✅ 定位成功: {province} {city}")
            return adcode
        else:
            print(f"⚠️ 定位失败: {data.get('info', '未知错误')}")
            return None
    
    except Exception as e:
        print(f"❌ 定位出错: {e}")
        return None


def get_city_adcode(city_name):
    """
    通过城市名称获取 adcode
    
    Args:
        city_name: 城市名称（如 "北京"、"上海"、"厦门"）
        
    Returns:
        str: 城市 adcode
        None: 获取失败
    """
    try:
        print(f"🔍 正在查询城市: {city_name}")
        
        params = {
            "key": AMAP_API_KEY,
            "address": city_name,
            "city": city_name
        }
        
        response = requests.get(AMAP_GEOCODE_API, params=params, timeout=5)
        data = response.json()
        
        if data.get("status") == "1" and data.get("geocodes"):
            geocodes = data.get("geocodes", [])
            if geocodes:
                adcode = geocodes[0].get("adcode")
                formatted_address = geocodes[0].get("formatted_address", city_name)
                print(f"✅ 找到城市: {formatted_address}")
                return adcode
        
        print(f"⚠️ 未找到城市: {city_name}")
        return None
    
    except Exception as e:
        print(f"❌ 查询城市出错: {e}")
        return None


def query_weather(city_name=None):
    """
    查询天气信息
    
    Args:
        city_name: 城市名称，如果为 None 则自动定位
        
    Returns:
        dict: 天气信息
        None: 查询失败
    """
    try:
        # 获取城市 adcode
        if city_name:
            adcode = get_city_adcode(city_name)
            if not adcode:
                return None
        else:
            adcode = get_current_city()
            if not adcode:
                print("⚠️ 无法定位，使用默认城市：北京")
                adcode = "110000"  # 默认北京
        
        print(f"🌤️ 正在查询天气...")
        
        params = {
            "key": AMAP_API_KEY,
            "city": adcode,
            "extensions": "base"  # base: 实况天气, all: 预报天气
        }
        
        response = requests.get(AMAP_WEATHER_API, params=params, timeout=5)
        data = response.json()
        
        if data.get("status") == "1" and data.get("lives"):
            lives = data.get("lives", [])[0]
            
            weather_info = {
                "province": lives.get("province", ""),
                "city": lives.get("city", ""),
                "weather": lives.get("weather", ""),
                "temperature": lives.get("temperature", ""),
                "winddirection": lives.get("winddirection", ""),
                "windpower": lives.get("windpower", ""),
                "humidity": lives.get("humidity", ""),
                "reporttime": lives.get("reporttime", "")
            }
            
            print(f"✅ 天气查询成功")
            return weather_info
        else:
            print(f"⚠️ 天气查询失败: {data.get('info', '未知错误')}")
            return None
    
    except Exception as e:
        print(f"❌ 天气查询出错: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_weather(city_name=None):
    """
    获取天气信息（供语音助手调用）
    
    Args:
        city_name: 城市名称，可以为空字符串或 None
        
    Returns:
        str: 天气描述文本
    """
    try:
        # 检查 API Key 是否配置
        if not AMAP_API_KEY or AMAP_API_KEY == "请在这里填入你的高德地图API Key":
            return "抱歉，天气查询功能未配置。请在 tools/weather_tool.py 中设置高德地图 API Key。"
        
        # 处理参数
        if city_name and isinstance(city_name, str):
            city_name = city_name.strip()
            # 移除常见的后缀
            city_name = city_name.replace("市", "").replace("的天气", "").replace("天气", "")
            if not city_name:
                city_name = None
        else:
            city_name = None
        
        # 查询天气
        weather_info = query_weather(city_name)
        
        if weather_info:
            province = weather_info["province"]
            city = weather_info["city"]
            weather = weather_info["weather"]
            temperature = weather_info["temperature"]
            winddirection = weather_info["winddirection"]
            windpower = weather_info["windpower"]
            humidity = weather_info["humidity"]
            reporttime = weather_info["reporttime"]
            
            # 构建回复
            location = f"{province}{city}" if province != city else city
            
            response = f"{location}现在的天气是{weather}，温度{temperature}度"
            
            # 添加风力信息
            if winddirection and windpower:
                response += f"，{winddirection}风{windpower}级"
            
            # 添加湿度信息
            if humidity:
                response += f"，湿度{humidity}%"
            
            # 添加更新时间
            if reporttime:
                response += f"。数据更新时间：{reporttime}"
            
            return response
        else:
            if city_name:
                return f"抱歉，无法查询到{city_name}的天气信息。请检查城市名称是否正确。"
            else:
                return "抱歉，无法获取天气信息。请稍后再试或指定城市名称。"
    
    except Exception as e:
        print(f"❌ 获取天气失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，天气查询出现错误：{str(e)}"


# ============ 测试代码 ============

if __name__ == "__main__":
    print("=" * 60)
    print("天气查询工具测试")
    print("=" * 60)
    
    # 测试1: 自动定位
    print("\n测试1: 自动定位当前城市天气")
    print("-" * 60)
    result = get_weather()
    print(f"\n结果: {result}")
    
    # 测试2: 指定城市
    print("\n" + "=" * 60)
    print("测试2: 查询北京天气")
    print("-" * 60)
    result = get_weather("北京")
    print(f"\n结果: {result}")
    
    # 测试3: 指定城市
    print("\n" + "=" * 60)
    print("测试3: 查询上海天气")
    print("-" * 60)
    result = get_weather("上海")
    print(f"\n结果: {result}")
    
    # 测试4: 指定城市
    print("\n" + "=" * 60)
    print("测试4: 查询厦门天气")
    print("-" * 60)
    result = get_weather("厦门")
    print(f"\n结果: {result}")
