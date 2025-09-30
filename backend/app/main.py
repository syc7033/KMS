from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api import health, config, metrics, alerts
from backend.app.core.config import settings

app = FastAPI(
    title="KMS API",
    description="关键生产指标实时监测与动态预警系统",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health.router, tags=["Health"])
app.include_router(config.router, tags=["Config"])
app.include_router(metrics.router, tags=["Metrics"])
app.include_router(alerts.router, tags=["Alerts"])


@app.get("/")
def root():
    return {
        "message": "KMS API Server",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
