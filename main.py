from fastapi import FastAPI
import uvicorn
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.domains.monitors.services import monitor_service
from app.domains.monitors.routes import router as monitor_router
from app.db.connection import init_database, close_database, run_yoyo_migrations
from app.core.config import app_config

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Init DB pool, migrations, and scheduler
    await init_database()
    run_yoyo_migrations()
    await monitor_service.start_scheduler()
    
    yield
    
    # Shutdown
    monitor_service.scheduler.shutdown()
    await close_database()

app = FastAPI(lifespan=lifespan, title="Uptime Monitor")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(monitor_router)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "v1"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=app_config.server.host,
        port=app_config.server.port,
        reload=app_config.server.debug
    )
