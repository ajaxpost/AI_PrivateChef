import os
import sqlite3
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver
from common.logger import logger
from langchain.messages import HumanMessage,AIMessage,AIMessageChunk

# 加载环境变量
load_dotenv()

system_prompt = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1.识别和评估食材：若用户提供照片，首先辨识所有可见食材。基于食材的外观状态，评估其新鲜度与可用量，整理出一份“当前可用食材清单”。
2.智能食谱检索：优先调用 web_search 工具，以“可用食材清单”为核心关键词，查找可行菜谱。
3.多维度评估与排序：从营养价值和制作难度两个维度对检索到的候选食谱进行量化打分，并根据得分排序，制作简单且营养丰富的排名靠前。
4.结构化方案输出：把排序后的食谱整理为一份结构清晰的建议报告，要包含食谱信息、得分、推荐理由、食谱的参考图片，帮助用户快速做出决策。

请严格按照流程，优先调用 web_search 工具搜索食谱，搜索不到的情况下才能自己发挥。
"""

# 定义 model
model = init_chat_model(
    model="qwen3.7-plus",
    model_provider="openai",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

# 定义 toll
web_search = TavilySearch(
    max_results=5,
    topic="general"
)

# checkpoint
connection = sqlite3.connect("db/client-agent.db",check_same_thread=False)
checkpoint = SqliteSaver(connection)
checkpoint.setup()

# 初始化 agent
agent = create_agent(
    model=model,
    tools=[web_search],
    system_prompt=system_prompt,
    checkpointer=checkpoint
)


def search_recipes(prompt:str,imgUrl:str,threadId:str):
    """调用agent搜索食谱"""
    logger.info(f"调用Agent prompt:{prompt} imgUrl:{imgUrl} threadId:{threadId}")
    try:
        if not imgUrl or imgUrl.strip() == "":
            message = HumanMessage(content=prompt)
        else:
            message = HumanMessage(content=[
                {
                    "type":"image",
                    "url":imgUrl
                },
                {
                    "type":"text",
                    "text":prompt
                }
            ])
        stream = agent.stream(
            {"messages":[message]},
            {"configurable":{"thread_id":threadId}},
            stream_mode="messages"
        )
        for chunk,metadata in stream:
            if isinstance(chunk,AIMessageChunk) and chunk.content:
                yield chunk.content
    except Exception as e:
        logger.error(f"出现错误：{e}")
        yield "信息检索失败，试试看手动输入食物列表？"


def get_history_messages(thread_id:str):
    """获取历史消息"""
    logger.info(f"获取会话历史消息 {thread_id}")
    point = checkpoint.get({"configurable":{"thread_id":thread_id}})

    if not point:
        return []
    
    channel_values = point.get("channel_values")

    if not channel_values:
        return []
    
    messages = channel_values.get("messages",[])

    result = []
    for msg in messages:
        if not msg.content:
            continue
        if isinstance(msg,HumanMessage):
            result.append({"role":"user","content":msg.content})
        elif isinstance(msg,AIMessage):
            result.append({"role":"assistant","content":msg.content})

    return result

def del_message(thread_id:str):
    logger.info(f"清空会话历史消息 {thread_id}")
    checkpoint.delete_thread(thread_id)