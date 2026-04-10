import pytest

from src.processor import DataProcessor


class TestDataProcessor:

    @pytest.fixture
    def processor(self, mock_repository, mock_validator):
        return DataProcessor(mock_repository, mock_validator)

    @pytest.mark.parametrize(
        "orders_with_duplicated_barcodes,orders_by_customer,expected_result",
        [
            (
                [],
                [
                    {"order_id": "1", "customer_id": "100"},
                    {"order_id": "2", "customer_id": "101"},
                ],
                [
                    {"order_id": "1", "customer_id": "100"},
                    {"order_id": "2", "customer_id": "101"},
                ],
            ),
            (
                [{"order_id": "2", "barcode": "111"}],
                [
                    {"order_id": "1", "customer_id": "100"},
                    {"order_id": "2", "customer_id": "101"},
                ],
                [{"order_id": "1", "customer_id": "100"}],
            ),
            (
                [{"order_id": "1", "barcode": "111"}],
                [{"order_id": "1", "customer_id": "100"}],
                [],
            ),
            ([], [], []),
        ],
    )
    def test_get_orders_by_customer(
        self,
        processor,
        mock_repository,
        mock_validator,
        orders_with_duplicated_barcodes,
        orders_by_customer,
        expected_result,
    ):
        mock_validator.orders_with_duplicated_barcodes = orders_with_duplicated_barcodes
        mock_repository.get_orders_by_customer.return_value = orders_by_customer
        result = list(processor.get_orders_by_customer())

        assert result == expected_result
        mock_repository.get_orders_by_customer.assert_called_once()

    @pytest.mark.parametrize(
        "order_id, orders_ids_with_duplicated_barcodes, top5_customer",
        [
            ("2", {"2"}, [{"customer_id": "100", "ticket_count": 5}]),
            ("3", {"3"}, []),
            (None, set(), []),
        ],
    )
    def test_get_top5_customers(
        self,
        mock_validator,
        mock_repository,
        processor,
        order_id,
        orders_ids_with_duplicated_barcodes,
        top5_customer,
    ):
        orders_with_duplicated_barcodes = []
        if order_id:
            orders_with_duplicated_barcodes = [
                {"order_id": order_id, "barcode": "111"},
            ]

        mock_validator.orders_with_duplicated_barcodes = orders_with_duplicated_barcodes
        mock_repository.get_top5_customers.return_value = top5_customer

        result = processor.get_top5_customers()

        assert result == top5_customer
        mock_repository.get_top5_customers.assert_called_once_with(
            orders_ids_with_duplicated_barcodes
        )

    @pytest.mark.parametrize(
        "duplicated_barcodes, unused_barcodes_amount",
        [({"111"}, 3), ({"111", "222"}, 0), (set(), 0)],
    )
    def test_get_unused_barcodes_amount(
        self,
        mock_repository,
        mock_validator,
        processor,
        duplicated_barcodes,
        unused_barcodes_amount,
    ):
        mock_validator.duplicated_barcodes = duplicated_barcodes
        mock_repository.get_unused_barcodes_amount.return_value = unused_barcodes_amount

        result = processor.get_unused_barcodes_amount()

        assert result == unused_barcodes_amount
        mock_repository.get_unused_barcodes_amount.assert_called_once_with(
            duplicated_barcodes
        )
