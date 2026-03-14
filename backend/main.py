"""
FastAPI 后端 API - 世界遗产列表展示
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .container import container as heritage_container
from .router import router as heritage_router  # noqa: E402
from .schemas import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理，启动时初始化"""
    await heritage_container.initialize()
    yield
    # 关闭时清理
    await heritage_container.close()


app = FastAPI(
    title="Heritage Journey API",
    description="世界遗产浏览器后端 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(heritage_router)


# ========== 基础端点 ==========


@app.get("/api/health", response_model=HealthResponse)
def health():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=5001)
