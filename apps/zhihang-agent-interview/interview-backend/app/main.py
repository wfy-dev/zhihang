from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, interview_ws, interview_manager, resume # 导入新路由
from app.services.llm_service import test_llm_connection # 导入测试函数

app = FastAPI(title="职航 AI 面试官后端")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api")
app.include_router(interview_ws.router)
app.include_router(interview_manager.router) # 注册新路由
app.include_router(resume.router, prefix="/api/resume", tags=["简历管理"])

@app.on_event("startup")
async def startup_event():
    print("--- 已注册的路由列表 ---")
    for route in app.routes:
        print(f"路径: {route.path}, 名称: {route.name}")
    
    # 在启动时执行大模型连接测试
    await test_llm_connection()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)