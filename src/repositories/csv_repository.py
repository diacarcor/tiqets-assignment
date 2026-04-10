from contextlib import contextmanager
import duckdb

from src.exceptions import ProcessingError
from src.repositories.repository import BaseRepository


class CsvRepository(BaseRepository):

    def __init__(self, orders_file: str, barcodes_file: str, conn):
        self.orders_file = orders_file
        self.barcodes_file = barcodes_file
        self.orders_file_schema = (
            "columns={'order_id': 'VARCHAR', 'customer_id': 'VARCHAR'}"
        )
        self.barcodes_file_schema = (
            "columns={'barcode': 'VARCHAR', 'order_id': 'VARCHAR'}"
        )
        self.conn = conn

    @classmethod
    @contextmanager
    def get_connection(cls):
        conn = duckdb.connect()
        try:
            yield conn
        finally:
            conn.close()

    def execute_query(self, query, params):
        try:
            return self.conn.execute(query, params)
        except duckdb.InvalidInputException as e:
            raise ProcessingError(f"Malformed CSV — check delimiter and encoding: {e}")
        except duckdb.Error as e:
            raise ProcessingError(f"Query execution failed: {e}")

    def get_duplicate_barcodes(self) -> set:
        query = f"""
                SELECT barcode FROM read_csv(?,{self.barcodes_file_schema})
                GROUP BY barcode HAVING COUNT(*) > 1
                """
        result = self.execute_query(query, [self.barcodes_file])
        return {row[0] for row in result.fetchall()}

    def get_orders_without_barcodes(self) -> set:
        query = f"""
                SELECT orders.order_id 
                FROM read_csv(?,{self.orders_file_schema}) orders
                LEFT JOIN read_csv(?, {self.barcodes_file_schema}) barcodes 
                ON orders.order_id = barcodes.order_id
                WHERE barcodes.barcode IS NULL
                """
        params = [self.orders_file, self.barcodes_file]
        result = self.execute_query(query, params)
        return {row[0] for row in result.fetchall()}

    def get_orders_with_duplicated_barcodes(self, duplicated_barcodes):
        if not duplicated_barcodes:
            return []
        params = [self.orders_file, self.barcodes_file]

        barcodes_filter = (
            f"barcodes.barcode IN ({','.join(['?'] * len(duplicated_barcodes))})"
        )
        params.extend(duplicated_barcodes)

        query = f"""
                SELECT orders.order_id, barcodes.barcode
                FROM read_csv(?,{self.orders_file_schema}) orders
                INNER JOIN read_csv(?, {self.barcodes_file_schema}) barcodes
                ON orders.order_id = barcodes.order_id
                WHERE {barcodes_filter}
                """
        result = self.execute_query(query, params)
        return self._result_to_named_dicts(result)

    def get_orders_by_customer(self):
        query = f"""
                SELECT orders.customer_id, orders.order_id, LIST(barcodes.barcode) as barcodes_ids
                FROM read_csv(?, {self.orders_file_schema}) orders
                INNER JOIN read_csv(?, {self.barcodes_file_schema}) barcodes
                ON orders.order_id = barcodes.order_id
                GROUP BY orders.customer_id, orders.order_id
                ORDER BY orders.customer_id
                """
        params = [self.orders_file, self.barcodes_file]
        result = self.execute_query(query, params)
        return self._stream_result_to_named_dicts(result)

    def get_top5_customers(self, orders_with_duplicated_barcodes):
        params = [self.orders_file, self.barcodes_file]

        orders_filter = ""
        if orders_with_duplicated_barcodes:
            orders_filter = f"WHERE orders.order_id NOT IN ({','.join(['?'] * len(orders_with_duplicated_barcodes))})"
            params.extend(orders_with_duplicated_barcodes)

        query = f"""
                SELECT orders.customer_id, COUNT(barcodes.barcode) as tickets_amount
                FROM read_csv(?, {self.orders_file_schema}) orders
                INNER JOIN read_csv(?, {self.barcodes_file_schema}) barcodes
                ON orders.order_id = barcodes.order_id
                {orders_filter}
                GROUP BY orders.customer_id
                ORDER BY tickets_amount DESC
                LIMIT 5;
                """
        result = self.execute_query(query, params)
        return self._result_to_named_dicts(result)

    def get_unused_barcodes_amount(self, duplicated_bar_codes):
        params = [self.barcodes_file]
        barcodes_filter = ""
        if duplicated_bar_codes:
            barcodes_filter = f"AND barcodes.barcode NOT IN ({','.join(['?'] * len(duplicated_bar_codes))})"
            params.extend(duplicated_bar_codes)

        query = f"""
                SELECT COUNT(*) as unused
                FROM read_csv(?, {self.barcodes_file_schema}) barcodes
                WHERE (order_id IS NULL OR order_id = '')
                {barcodes_filter}
                """

        return self.execute_query(query, params).fetchone()[0]
