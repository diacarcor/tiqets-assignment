import csv
import os


class FileValidator:

    def __init__(self, orders_file: str, barcodes_file: str):
        self.orders_file = orders_file
        self.barcodes_file = barcodes_file

    def validate_files(self):
        self._validate_file(self.orders_file)
        self._validate_file(self.barcodes_file)

        self._validate_content(self.orders_file, ["order_id", "customer_id"])
        self._validate_content(self.barcodes_file, ["barcode", "order_id"])

    def _validate_file(self, file_path: str):
        abs_path = os.path.abspath(file_path)

        if not os.path.exists(abs_path):
            raise ValueError(f"File not found: {file_path}")
        if not os.path.isfile(abs_path):
            raise ValueError(f"Path is not a file: {file_path}")
        if not file_path.lower().endswith(".csv"):
            raise ValueError(f"File must be a CSV: {file_path}")

    def _validate_content(self, file_path: str, expected_columns: list):
        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            columns_header = next(reader)
            missing_columns = set(expected_columns) - set(columns_header)
            if missing_columns:
                raise ValueError(
                    f"File {file_path} has missing columns: {", ".join(missing_columns)}"
                )

            first_row = next(reader, None)
            if first_row is None:
                raise ValueError(f"File {file_path} has no data rows")
