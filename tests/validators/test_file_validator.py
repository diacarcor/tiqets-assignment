import pytest

from src.validators.file_validator import FileValidator


class TestFileValidator:

    def test_validate_files(self, valid_orders_file, valid_barcodes_file):
        validator = FileValidator(valid_orders_file, valid_barcodes_file)
        validator.validate_files()

    def test_error_orders_file_not_found(self, tmp_path, valid_barcodes_file):
        orders_file = tmp_path / "orders.csv"
        validator = FileValidator(orders_file, valid_barcodes_file)

        with pytest.raises(ValueError, match=f"File not found: {orders_file}"):
            validator._validate_file(orders_file)

    def test_error_path_is_not_file(self, tmp_path, valid_barcodes_file):
        validator = FileValidator(tmp_path, valid_barcodes_file)

        with pytest.raises(ValueError, match=f"Path is not a file: {tmp_path}"):
            validator._validate_file(tmp_path)

    def test_error_path_is_not_csv(self, valid_orders_file, invalid_type_file):
        validator = FileValidator(valid_orders_file, invalid_type_file)

        with pytest.raises(
            ValueError, match=f"File must be a CSV: {invalid_type_file}"
        ):
            validator._validate_file(invalid_type_file)

    def test_empty(self, valid_orders_file, empty_type_file):
        expected_columns = ["barcode", "order_id"]
        validator = FileValidator(valid_orders_file, empty_type_file)

        with pytest.raises(
            ValueError, match=f"File {empty_type_file} has no data rows"
        ):
            validator._validate_content(empty_type_file, expected_columns)

    def test_invalid_columns(self, valid_orders_file, file_with_invalid_columns):
        expected_columns = ["barcode", "order_id"]
        validator = FileValidator(valid_orders_file, file_with_invalid_columns)

        with pytest.raises(
            ValueError,
            match=f"File {file_with_invalid_columns} has missing columns: barcode",
        ):
            validator._validate_content(file_with_invalid_columns, expected_columns)
