from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from common.logger import setup_logging,logger
from api.v1 import oss,chat
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse,FileResponse
import os

# 初始化日志配置
setup_logging()

app = FastAPI(
    title="AI 私厨",
    description="私厨",
    version="0.1.0"
)

# 解决跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境建议指定插件的 ID 或具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载路由
app.include_router(chat.router,prefix="/api/v1",tags=['chat'])
app.include_router(oss.router,prefix="/api/v1",tags=['oss_oss_oss'])


static_dir = os.path.join(os.path.dirname(__file__),"static")
if os.path.exists(static_dir):
    app.mount("/",StaticFiles(directory=static_dir,html=True),name="static")

@app.get("/{path:path}",include_in_schema=False)
def fallback(path:str):
    # 排除 api 请求
    if path.startswith("api/"):
        return JSONResponse({"error":"Not Found"},status_code=404)
    # 静态资源访问
    filepath = os.path.join(static_dir,path)
    if os.path.isfile(filepath):
        return FileResponse(filepath)
    # index html
    indexpath = os.path.join(static_dir,'index.html')
    if os.path.isfile(indexpath):
        return FileResponse(indexpath)
    # 兜底展示
    return JSONResponse({"message":"你的AI私厨已上线","status":"ok"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)