"""
FastAPI 后端 API - 世界遗产列表展示 + 基金净值
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .fund.container import fund_container
from .heritage.container import container as heritage_container
from .heritage.schemas import HealthResponse
from .movie.tmdb_client import TMDBClient  # noqa: E402
from .router import fund_router, heritage_router, movie_router  # noqa: E402
from .router.cinema_router import router as cinema_router  # noqa: E402
from .router.llm_router import router as llm_router  # noqa: E402
from .router.movie_admin_router import router as movie_admin_router  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理，启动时初始化"""
    await heritage_container.initialize()
    await fund_container.initialize()
    yield
    # 关闭时清理
    await heritage_container.close()
    await fund_container.close()
    await TMDBClient.close_global()


app = FastAPI(
    title="Life Tracker API",
    description="世界遗产浏览器 + 基金净值后端 API",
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
app.include_router(fund_router)
app.include_router(movie_router)
app.include_router(movie_admin_router)
app.include_router(cinema_router)
app.include_router(llm_router)


# ========== 基础端点 ==========


@app.get("/api/health", response_model=HealthResponse)
def health():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=5001)
