from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.demo import router as demo_router
from app.api.routes.uploads import router as upload_router
from app.api.routes.chat import router as chat_router
from app.api.routes.analyze import router as analyze_router
from app.api.routes.reports import router as reports_router
from app.api.routes.records import router as records_router
from app.core.config import settings

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(demo_router)
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(analyze_router)
app.include_router(reports_router)
app.include_router(records_router)
