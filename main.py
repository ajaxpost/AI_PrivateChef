from dotenv import load_dotenv
from langchain.tools import tool
from langchain.agents import create_agent

load_dotenv()

@tool
def getWeather(city:str) -> str:
    """
    获取某个城市的天气清空
    Args:
        city: 城市名称
    """
    return f"这个城市 {city} 当前是晴天"

agent = create_agent(model="deepseek-chat",tools=[getWeather])

response = agent.invoke({
    "messages":[
        {"role":"user","content":"北京今天天气怎么样？"}
    ]
})

print(response)

for msg in response['messages']:
    print(msg)
    print("-" * 20)