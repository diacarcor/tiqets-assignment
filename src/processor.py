from src.repositories.repository import BaseRepository
from src.validators.data_validator import DataValidator


class DataProcessor:

    def __init__(self, repository: BaseRepository, data_validator: DataValidator):
        self.repository = repository
        self.data_validator = data_validator

    def get_orders_by_customer(self):
        orders_by_customer_cursor = self.repository.get_orders_by_customer()

        for row in orders_by_customer_cursor:
            order_id = row["order_id"]
            if order_id in self._get_orders_ids_with_duplicated_barcodes():
                continue
            yield row

    def get_top5_customers(self):
        return self.repository.get_top5_customers(
            self._get_orders_ids_with_duplicated_barcodes()
        )

    def get_unused_barcodes_amount(self):
        return self.repository.get_unused_barcodes_amount(
            self.data_validator.duplicated_barcodes
        )

    def _get_orders_ids_with_duplicated_barcodes(self):
        return {
            order["order_id"]
            for order in self.data_validator.orders_with_duplicated_barcodes
        }
