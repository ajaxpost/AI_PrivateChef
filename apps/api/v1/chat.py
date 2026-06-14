from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from modules.schemas import ChatRequest
from agent.client_agent import search_recipes,get_history_messages,del_message

router = APIRouter()

@router.post("/chat/stream")
def stream_chat(request:ChatRequest):
    """流式对话"""
    return StreamingResponse(
        search_recipes(request.message,request.image_url,request.thread_id),
        media_type="text/event-stream"
    )

@router.get("/chat/messages")
def getMessage(thread_id:str):
    """获取历史消息"""
    messages = get_history_messages(thread_id)
    return {"messages":messages}

@router.delete("/chat/messages")
def delMessage(thread_id:str):
    """删除历史消息"""
    del_message(thread_id)
    return {"success":True}