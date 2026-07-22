import logging
from datetime import UTC, datetime
from typing import Any

from src.database.azure_repository import AzureRepository
from src.model.input_model import InputModel

logger = logging.getLogger(__name__)


class InputProcessingService:
    def __init__(self, azure_repository: AzureRepository):
        self.azure_repository: AzureRepository = azure_repository

    def process_input(
        self, input_data: dict[str, Any], container_name: str, topic_name: str
    ) -> dict:
        repo_data = InputModel(
            container_name=container_name,
            topic_name=topic_name,
            creation_date_time=datetime.now(UTC),
            data=input_data,
        )
        logger.info("Processed input data into InputModel: %s", repo_data)
        processed_data = self.azure_repository.create_item(
            item=repo_data.model_dump(), container_name=container_name
        )
        return processed_data
