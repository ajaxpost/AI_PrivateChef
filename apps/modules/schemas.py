from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message:str
    # Optional 代表字段可选
    image_url:Optional[str] = None
    thread_id:str