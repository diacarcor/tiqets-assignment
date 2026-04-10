import pytest
import duckdb
from unittest.mock import MagicMock, ANY

from src.repositories.csv_repository import CsvRepository
from src.exceptions import ProcessingError


class TestCsvRepository:

    @pytest.fixture
    def repository(self, mock_conn):
        return CsvRepository("orders.csv", "barcodes.csv", mock_conn)

    def test_execute_query(self, repository, mock_conn):
        mock_result = MagicMock()
        mock_conn.execute.return_value = mock_result

        result = repository.execute_query("SELECT 1", [])

        assert result == mock_result
        mock_conn.execute.assert_called_once_with("SELECT 1", [])

    def test_error_on_invalid_input_execute_query(self, repository, mock_conn):
        mock_conn.execute.side_effect = duckdb.InvalidInputException("bad csv")
        with pytest.raises(
            ProcessingError,
            match="Malformed CSV — check delimiter and encoding: bad csv",
        ):
            repository.execute_query("SELECT 1", [])

    def test_error_on_duckdb_error_execute_query(self, repository, mock_conn):
        mock_conn.execute.side_effect = duckdb.Error("query failed")
        with pytest.raises(
            ProcessingError, match="Query execution failed: query failed"
        ):
            repository.execute_query("SELECT 1", [])

    @pytest.mark.parametrize(
        "duplicated_barcodes,expected_result",
        [([("111",), ("222",)], {"111", "222"}), ([], set())],
    )
    def test_get_duplicate_barcodes(
        self, repository, mock_conn, duplicated_barcodes, expected_result
    ):
        mock_conn.execute.return_value.fetchall.return_value = duplicated_barcodes
        result = repository.get_duplicate_barcodes()

        assert result == expected_result
        mock_conn.execute.assert_called_once_with(ANY, ["barcodes.csv"])

    @pytest.mark.parametrize(
        "query_result,expected_result", [([("1",), ("2",)], {"1", "2"}), ([], set())]
    )
    def test_get_orders_without_barcode(
        self, repository, mock_conn, query_result, expected_result
    ):
        mock_conn.execute.return_value.fetchall.return_value = query_result
        result = repository.get_orders_without_barcodes()
        assert result == expected_result
        mock_conn.execute.assert_called_once_with(ANY, ["orders.csv", "barcodes.csv"])

    @pytest.mark.parametrize(
        "duplicated_barcodes,barcodes_filter, query_result, expected_result,is_query_executed",
        [
            (set(), [], [], [], False),
            (
                {"111"},
                "111",
                [("1", "111")],
                [{"order_id": "1", "barcode": "111"}],
                True,
            ),
            ({"111"}, "111", [], [], True),
        ],
    )
    def test_get_orders_with_duplicated_barcodes(
        self,
        repository,
        mock_conn,
        query_result,
        duplicated_barcodes,
        barcodes_filter,
        expected_result,
        is_query_executed,
    ):
        mock_result = MagicMock()
        mock_result.description = [("order_id",), ("barcode",)]
        mock_result.fetchall.return_value = query_result
        mock_conn.execute.return_value = mock_result

        result = repository.get_orders_with_duplicated_barcodes(duplicated_barcodes)

        assert result == expected_result

        if not is_query_executed:
            mock_conn.execute.assert_not_called()
        else:
            mock_conn.execute.assert_called_once_with(
                ANY, ["orders.csv", "barcodes.csv", barcodes_filter]
            )

    @pytest.mark.parametrize(
        "query_result, expected_result",
        [
            (
                [("100", "1", ["111"]), None],
                [{"customer_id": "100", "order_id": "1", "barcodes_ids": ["111"]}],
            ),
            (None, []),
        ],
    )
    def test_get_orders_by_customer(
        self, repository, mock_conn, query_result, expected_result
    ):
        mock_result = MagicMock()
        mock_result.description = [("customer_id",), ("order_id",), ("barcodes_ids",)]
        if query_result:
            mock_result.fetchone.side_effect = query_result
        mock_result.fetchone.return_value = query_result
        mock_conn.execute.return_value = mock_result

        result = list(repository.get_orders_by_customer())

        assert result == expected_result
        mock_conn.execute.assert_called_once_with(ANY, ["orders.csv", "barcodes.csv"])
        mock_result.fetchone.assert_called()

    def test_get_top5_customers(self, repository, mock_conn):
        mock_result = MagicMock()
        mock_result.description = [("customer_id",), ("tickets_amount",)]
        mock_result.fetchall.return_value = [("100", 5), ("101", 3)]
        mock_conn.execute.return_value = mock_result
        result = repository.get_top5_customers(set())
        assert result == [
            {"customer_id": "100", "tickets_amount": 5},
            {"customer_id": "101", "tickets_amount": 3},
        ]
        mock_conn.execute.assert_called_once_with(ANY, ["orders.csv", "barcodes.csv"])

    @pytest.mark.parametrize(
        "orders_with_duplicated_barcodes, expected_params",
        [
            (set(), ["orders.csv", "barcodes.csv"]),
            ({"1"}, ["orders.csv", "barcodes.csv", "1"]),
        ],
    )
    def test_params_get_top5_customers(
        self, repository, mock_conn, orders_with_duplicated_barcodes, expected_params
    ):

        mock_result = MagicMock()
        mock_result.description = [("customer_id",), ("tickets_amount",)]
        mock_result.fetchall.return_value = []
        mock_conn.execute.return_value = mock_result

        repository.get_top5_customers(orders_with_duplicated_barcodes)

        mock_conn.execute.assert_called_once_with(ANY, expected_params)

    def test_get_unused_barcodes_amount(self, repository, mock_conn):
        unused_barcodes_amount = 7
        mock_conn.execute.return_value.fetchone.return_value = (unused_barcodes_amount,)
        result = repository.get_unused_barcodes_amount(set())

        assert result == unused_barcodes_amount
        mock_conn.execute.assert_called_once()

    @pytest.mark.parametrize(
        "duplicated_bar_codes, expected_params",
        [
            (set(), ["barcodes.csv"]),
            ({"111"}, ["barcodes.csv", "111"]),
        ],
    )
    def test_params_get_unused_barcodes_amount(
        self, repository, mock_conn, duplicated_bar_codes, expected_params
    ):
        mock_conn.execute.return_value.fetchone.return_value = (0,)
        repository.get_unused_barcodes_amount(duplicated_bar_codes)
        mock_conn.execute.assert_called_once_with(ANY, expected_params)
