from fastapi import APIRouter
from fastapi.responses import JSONResponse
from starlette.status import HTTP_200_OK, HTTP_500_INTERNAL_SERVER_ERROR

from logger import setup_logging
from readyaml import RYS

properties = RYS.readyamlcontent()
logger = setup_logging(__name__)

router = APIRouter()

# API For Health Check
@router.get(
    properties["systemInfo"]["API"]["Endpoints"]["HealthCheck"],
    status_code=HTTP_200_OK,
    tags=["System"],
    summary="Check API health",
    description="This endpoint verifies that the API is running and responsive.")
async def health_check():
    try:
        logger.info("Health Check API Called")
        return {"Status": "OK"}
    except Exception as e:
        logger.error(f"Error occurred while calling Health Check API: {e}")
        return JSONResponse(status_code=HTTP_500_INTERNAL_SERVER_ERROR,
                            content={"error": "Internal Server Error", "details": str(e)})

# API For System Information
@router.get(
    properties["systemInfo"]["API"]["Endpoints"]["SystemInfo"],  # use a different endpoint
    status_code=HTTP_200_OK,
    tags=["System"],
    summary="Return Project Summary Details",
    description="This endpoint returns the project version and relevant Project details.")
async def system_info():
    try:
        logger.info("System Info API Called")
        return {
            "apiVersion": properties["apiVersion"],
            "apiAuthor": properties["apiAuthor"],
            "apiTechStack": properties["apiTechStack"],
            "apiTitle": properties["systemInfo"]["API"]["Info"]["Title"],
            "logging": {
                "logLevel": properties["systemInfo"]["Logging"]["logLevel"],
                "logFile": properties["systemInfo"]["Logging"]["logFile"]
            },
            "database": {
                "engine": properties["systemInfo"]["Database"]["databaseUrl"].split(":")[0],
                "poolSize": properties["systemInfo"]["Database"]["min_pool_size"],
                "maxOverflow": properties["systemInfo"]["Database"]["max_pool_size"]
            }
        }
    except Exception as e:
        logger.error(f"Error occurred while calling System Info API: {e}")
        return JSONResponse(status_code=HTTP_500_INTERNAL_SERVER_ERROR,
                            content={"error": "Internal Server Error", "details": str(e)})
