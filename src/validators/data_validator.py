import logging

from functools import cached_property
from src.repositories.repository import BaseRepository

logger = logging.getLogger(__name__)


class DataValidator:

    def __init__(self, repository: BaseRepository):
        self.repository = repository

    @cached_property
    def duplicated_barcodes(self):
        return self.repository.get_duplicate_barcodes()

    @cached_property
    def orders_without_barcodes(self):
        return self.repository.get_orders_without_barcodes()

    @cached_property
    def orders_with_duplicated_barcodes(self):
        return self.repository.get_orders_with_duplicated_barcodes(
            self.duplicated_barcodes
        )
