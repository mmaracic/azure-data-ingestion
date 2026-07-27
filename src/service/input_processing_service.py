import logging
from datetime import UTC, datetime
from typing import Any

from src.database.azure_repository import AzureRepository
from src.model.input_model import InputModel

logger = logging.getLogger(__name__)


class InputProcessingService:
    def __init__(self, azure_repository: AzureRepository):
        self.azure_repository: AzureRepository = azure_repository

    def add_input_to_container(
        self, input_data: dict[str, Any], container_name: str, topic_name: str
    ) -> dict:
        """Process input data and add it to the specified container in Azure Cosmos DB.

        Args:
            input_data (dict[str, Any]): The input data to be processed.
            container_name (str): The name of the container to add the item to.
            topic_name (str): The topic name associated with the input data.

        Returns:
            dict: The processed data as stored in the container.

        """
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

    def add_input_to_lmited_container(
        self,
        input_data: dict[str, Any],
        container_name: str,
        topic_name: str,
        limit: int,
    ) -> dict:
        """Process input data and add it to the specified container in Azure Cosmos DB,
        ensuring that the number of items in the container does not exceed the specified limit.
        Removes the oldest items if the limit is exceeded.

        Args:
            input_data (dict[str, Any]): The input data to be processed.
            container_name (str): The name of the container to add the item to.
            topic_name (str): The topic name associated with the input data.
            limit (int): The maximum number of items allowed in the container.

        Returns:
            dict: The processed data as stored in the container.

        """
        repo_data = InputModel(
            container_name=container_name,
            topic_name=topic_name,
            creation_date_time=datetime.now(UTC),
            data=input_data,
        )
        logger.info("Processed input data into InputModel: %s", repo_data)
        item_count = self.azure_repository.count_items(container_name=container_name)
        excess_items = (
            item_count - limit + 1
        )  # Limit + 1 because we are adding a new item, so we need to check if the limit is exceeded after adding the new item
        logger.info(
            "Current item count: %d, Limit: %d, Excess items to delete: %d",
            item_count,
            limit,
            excess_items,
        )
        if excess_items > 0:
            oldest_items = self.azure_repository.read_oldest_items(
                limit=excess_items, container_name=container_name
            )
            for item in oldest_items:
                self.azure_repository.delete_item(
                    item_id=item["id"], container_name=container_name
                )
                logger.info(
                    "Deleted oldest item with ID: %s from container: %s",
                    item["id"],
                    container_name,
                )
        processed_data = self.azure_repository.create_item(
            item=repo_data.model_dump(), container_name=container_name
        )
        return processed_data
