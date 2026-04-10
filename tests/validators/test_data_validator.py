import pytest

from src.validators.data_validator import DataValidator


class TestDataValidator:

    @pytest.fixture
    def validator(self, mock_repository):
        return DataValidator(mock_repository)

    @pytest.mark.parametrize("duplicated_barcodes", [{"1111", "1212"}, set()])
    def test_duplicated_barcodes(self, mock_repository, validator, duplicated_barcodes):
        mock_repository.get_duplicate_barcodes.return_value = duplicated_barcodes

        assert validator.duplicated_barcodes == duplicated_barcodes
        mock_repository.get_duplicate_barcodes.assert_called_once()

    def test_cached_duplicated_barcodes(self, mock_repository, validator):
        mock_repository.get_duplicate_barcodes.return_value = {"111345"}

        first_call = validator.duplicated_barcodes
        second_call = validator.duplicated_barcodes

        assert first_call == second_call
        mock_repository.get_duplicate_barcodes.assert_called_once()

    @pytest.mark.parametrize("orders_without_barcodes", [{"10", "100"}, set()])
    def test_orders_without_barcodes(
        self, mock_repository, validator, orders_without_barcodes
    ):
        mock_repository.get_orders_without_barcodes.return_value = (
            orders_without_barcodes
        )

        assert validator.orders_without_barcodes == orders_without_barcodes
        mock_repository.get_orders_without_barcodes.assert_called_once()

    def test_cached_orders_without_barcodes(self, mock_repository, validator):
        mock_repository.get_orders_without_barcodes.return_value = {"10", "100"}

        first_call = validator.orders_without_barcodes
        second_call = validator.orders_without_barcodes

        assert first_call == second_call
        mock_repository.get_orders_without_barcodes.assert_called_once()

    @pytest.mark.parametrize(
        "orders_with_duplicated_barcodes, duplicated_barcodes",
        [([{"order_id": "10", "barcode": "11134"}], {"11134", "11135"}), ([], set())],
    )
    def test_orders_with_duplicated_barcodes(
        self,
        mock_repository,
        validator,
        duplicated_barcodes,
        orders_with_duplicated_barcodes,
    ):
        validator.duplicated_barcodes = duplicated_barcodes
        mock_repository.get_orders_with_duplicated_barcodes.return_value = (
            orders_with_duplicated_barcodes
        )

        assert (
            validator.orders_with_duplicated_barcodes == orders_with_duplicated_barcodes
        )
        mock_repository.get_orders_with_duplicated_barcodes.assert_called_once_with(
            duplicated_barcodes
        )

    def test_cached_orders_with_duplicated_barcodes(self, mock_repository, validator):
        orders_with_duplicated_barcodes = [{"order_id": "10", "barcode": "11134"}]
        duplicated_barcodes = {"112345"}
        validator.duplicated_barcodes = duplicated_barcodes
        mock_repository.get_orders_with_duplicated_barcodes.return_value = (
            orders_with_duplicated_barcodes
        )

        first_call = validator.orders_with_duplicated_barcodes
        second_call = validator.orders_with_duplicated_barcodes

        assert first_call == second_call
        mock_repository.get_orders_with_duplicated_barcodes.assert_called_once_with(
            duplicated_barcodes
        )
