import pytest
from unittest.mock import MagicMock


@pytest.fixture()
def valid_orders_file(tmp_path):
    orders_file = tmp_path / "orders.csv"
    orders_file.write_text("order_id,customer_id\n1,100\n", encoding="utf-8")
    return str(orders_file)


@pytest.fixture()
def valid_barcodes_file(tmp_path):
    barcodes_file = tmp_path / "barcodes.csv"
    barcodes_file.write_text("barcode,order_id\n11167,1\n", encoding="utf-8")
    return str(barcodes_file)


@pytest.fixture()
def invalid_type_file(tmp_path):
    barcodes_file = tmp_path / "barcodes.txt"
    barcodes_file.write_text("barcode,order_id\n11167,1\n", encoding="utf-8")
    return str(barcodes_file)


@pytest.fixture()
def empty_type_file(tmp_path):
    barcodes_file = tmp_path / "barcodes.txt"
    barcodes_file.write_text("barcode,order_id\n", encoding="utf-8")
    return str(barcodes_file)


@pytest.fixture()
def file_with_invalid_columns(tmp_path):
    barcodes_file = tmp_path / "barcodes.txt"
    barcodes_file.write_text("barcodes,order_id\n", encoding="utf-8")
    return str(barcodes_file)


@pytest.fixture
def mock_repository():
    return MagicMock()


@pytest.fixture
def mock_validator():
    return MagicMock()


@pytest.fixture
def mock_conn():
    return MagicMock()
