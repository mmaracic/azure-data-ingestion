import logging
from contextlib import asynccontextmanager
from typing import Annotated, Any

import fastapi
from fastapi import Body, Request
from fastapi.responses import JSONResponse

from src.config.environment_config import EnvironmentConfig
from src.database.azure_repository import AzureRepository
from src.service.input_processing_service import InputProcessingService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: fastapi.FastAPI):
    """
    Lifespan context manager for the FastAPI application.
    """
    settings = EnvironmentConfig()
    logger.info("Settings: %s", settings)
    app.state.azure_repository = AzureRepository(
        connection_string=settings.azure_cosmos_connection_string,
        database_name=settings.azure_cosmos_database_name,
        container_name="your_container_name",  # Replace with your actual container name
    )
    app.state.service = InputProcessingService(app.state.azure_repository)
    yield


app = fastapi.FastAPI(lifespan=lifespan)


@app.post("/post_input")
async def post_input(
    request: Request,
    data: Annotated[dict[str, Any], Body()],
    container_name: str,
    topic_name: str,
):
    logger.info(
        "Received request with container_name: %s, topic_name: %s",
        container_name,
        topic_name,
    )
    service: InputProcessingService = request.app.state.service
    try:
        processed_data = service.add_input_to_container(
            data, container_name, topic_name
        )
        return processed_data
    except Exception as e:
        logger.exception("Error processing request")
        return JSONResponse(
            status_code=500, content={"error": type(e).__name__, "detail": str(e)}
        )


@app.post("/post_limited_input")
async def post_limited_input(
    request: Request,
    data: Annotated[dict[str, Any], Body()],
    container_name: str,
    topic_name: str,
    limit: int,
):
    logger.info(
        "Received request with container_name: %s, topic_name: %s and limit: %d",
        container_name,
        topic_name,
        limit,
    )
    if limit <= 0:
        return JSONResponse(
            status_code=400,
            content={
                "error": "Invalid limit",
                "detail": "Limit must be greater than 0",
            },
        )
    service: InputProcessingService = request.app.state.service
    try:
        processed_data = service.add_input_to_lmited_container(
            data, container_name, topic_name, limit=limit
        )
        return processed_data
    except Exception as e:
        logger.exception("Error processing request")
        return JSONResponse(
            status_code=500, content={"error": type(e).__name__, "detail": str(e)}
        )
