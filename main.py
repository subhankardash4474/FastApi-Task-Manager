import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.exceptions import HTTPException as StarletteHTTPException

from database import DatabaseConnection
from logger import setup_logging
from model import Base
from readyaml import RYS
from routers.authentication import router as auth_router
from routers.system import router as sys_router
from routers.task import router as task_router

load_dotenv()
properties = RYS.readyamlcontent()
logger = setup_logging(__name__)
db = DatabaseConnection()
is_dev = os.environ.get("ENVIRONMENT", "Development") == "Development"

Base.metadata.create_all(bind=db.engine)

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

taskmanager = FastAPI(
    title=properties["systemInfo"]["API"]["Info"]["Title"],
    description=properties["systemInfo"]["API"]["Info"]["Details"],
    version="1.0.0",
    contact={"name": "Subhankar Dash", "email": "subhankar4474@gmail.com"},
    docs_url="/documentation"
)

taskmanager.state.limiter = limiter
taskmanager.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

taskmanager.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if is_dev else [os.environ.get("ALLOWED_ORIGINS", "")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@taskmanager.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    logger.error(f"HTTP {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error": {"code": exc.status_code, "message": exc.detail}}
    )


@taskmanager.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": 422,
                "type": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": exc.errors()
            }
        }
    )


@taskmanager.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    detail = str(exc) if is_dev else "Something went wrong"
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": {"code": 500, "message": detail}}
    )


taskmanager.include_router(auth_router)
taskmanager.include_router(sys_router)
taskmanager.include_router(task_router)
