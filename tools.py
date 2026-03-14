from datetime import datetime
import requests
from simpleeval import simple_eval

def get_current_time():
    try:
        now=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"当前时间：{now}"
    except Exception as e:
        return f"获取时间失败：{str(e)}"

def calculate(expression):
    try:
        for char in expression:
            if char not in "0123456789+-*/()":
                return "错误：仅支持数字、+、-、*、/、()"
        result=simple_eval(expression.strip())
        return f"计算结果：{result}"
    except Exception as e:
        return f"计算失败：{str(e)}"

def get_weather(city):
    try:
        if not city:
            return "错误：请输入城市名称"
        url="https://api.seniverse.com/v3/weather/now.json"
        params={
                "location":city,
                "key":"Sn9O7a-Cj0YTrwjiS",
                "language":"zh-Hans",
                "unit":"c"
                }
        r=requests.get(url,params=params)
        data=r.json()
        result=data["results"][0]
        city=result["location"]["name"]
        weather_text = result["now"]["text"]
        temperature = result["now"]["temperature"]
        last_update = result["last_update"]
        return {
            "城市":city,
            "天气":weather_text,
            "温度":temperature,
            "更新时间":last_update.replace('T', ' ').split('+')[0]
        }

    except Exception as e:
        return f"天气服务异常：{str(e)}"

tools=[
    {
        "type":"function",
        "function":
            {
                "name":"get_current_time",
                "description":"获取当前系统时间",
                "parameters":
                    {
                       "type":"object",
                        "properties":{}
                    },
                "required":[]
            }
    },
    {
        "type":"function",
        "function":
            {
                "name":"calculate",
                "description":"计算数学表达式，支持加减乘除",
                "parameters":
                    {
                        "type":"object",
                        "properties":
                            {
                                "expression":
                                    {
                                        "type":"string",
                                        "description":"数学表达式，如 1+2*3"
                                    }
                            }
                    },
                "required":["expression"]
                }
        },
    {
        "type":"function",
        "function":
            {
                "name":"get_weather",
                "description":"查询城市实时天气，支持全国城市",
                "parameters":
                    {
                        "type":"object",
                        "properties":
                            {
                                "city":
                                    {
                                        "type":"string",
                                        "description":"城市名，如 北京"
                                    }
                            }
                    },
                "required":["city"]
                }
        }
]

TOOL_FUNCTIONS={
    "get_current_time":get_current_time,
    "calculate":calculate,
    "get_weather":get_weather
}