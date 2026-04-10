from abc import ABC, abstractmethod


class BaseRepository(ABC):

    @classmethod
    @abstractmethod
    def get_connection(cls):
        pass

    def _result_to_named_dicts(self, result) -> list:
        columns = [desc[0] for desc in result.description]
        return [dict(zip(columns, row)) for row in result.fetchall()]

    def _stream_result_to_named_dicts(self, result):
        columns = [desc[0] for desc in result.description]
        while row := result.fetchone():
            yield dict(zip(columns, row))

    @abstractmethod
    def get_duplicate_barcodes(self) -> set:
        pass

    @abstractmethod
    def get_orders_without_barcodes(self) -> set:
        pass

    @abstractmethod
    def get_orders_with_duplicated_barcodes(self, duplicated_bar_codes) -> list[dict]:
        pass

    @abstractmethod
    def get_orders_by_customer(self):
        pass

    @abstractmethod
    def get_top5_customers(self, orders_with_duplicated_barcodes):
        pass

    @abstractmethod
    def get_unused_barcodes_amount(self, duplicated_bar_codes):
        pass
