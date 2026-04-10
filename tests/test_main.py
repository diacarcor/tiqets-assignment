import logging
import pytest
from unittest.mock import MagicMock, patch

import src.main as main
from src.exceptions import ProcessingError, OutputError


@pytest.fixture
def mock_args():
    args = MagicMock()
    args.barcodes = "barcodes.csv"
    args.orders = "orders.csv"
    args.output = "output.csv"
    return args


@pytest.fixture
def mock_repository():
    repo = MagicMock()
    repo.get_top5_customers.return_value = [...]
    return repo


@pytest.fixture
def mock_processor(mock_repository):
    processor = MagicMock()
    processor.get_orders_by_customer.return_value = [
        {"customer_id": "1", "order_id": "10", "barcodes_ids": ["111"]}
    ]
    processor.get_top5_customers.return_value = [
        {"customer_id": "1", "tickets_amount": 5}
    ]
    processor.get_unused_barcodes_amount.return_value = 5
    return processor


def test_parse_arguments():
    orders_file = "orders.csv.csv"
    barcodes_file = "barcodes.csv"
    output_file = "output.csv"

    with patch(
        "sys.argv",
        [
            "prog",
            "--barcodes",
            barcodes_file,
            "--orders",
            orders_file,
            "--output",
            output_file,
        ],
    ):
        args = main.parse_arguments()

    assert args.barcodes == barcodes_file
    assert args.orders == orders_file
    assert args.output == output_file


def test_error_parse_arguments():
    orders_file = "orders.csv.csv"
    barcodes_file = "barcodes.csv"

    with patch(
        "sys.argv",
        [
            "prog",
            "--barcodes",
            barcodes_file,
            "--orders",
            orders_file,
        ],
    ):
        with pytest.raises(SystemExit):
            main.parse_arguments()


def test_main_successful(mock_args, mock_repository, mock_processor):
    duplicated_barcodes = ["1111", "1112"]
    orders_without_barcodes = ["100"]
    orders_with_duplicated_barcodes = ["10"]

    mock_conn = MagicMock()
    expected_conn = MagicMock()
    mock_conn.__enter__ = MagicMock(return_value=expected_conn)
    mock_conn.__exit__ = MagicMock(return_value=False)

    with (
        patch("src.main.setup_logger"),
        patch("src.main.parse_arguments", return_value=mock_args),
        patch("src.main.CsvRepository") as mock_csv_repo,
        patch("src.main.FileValidator") as mock_file_validator,
        patch("src.main.DataValidator") as mock_data_validator,
        patch(
            "src.main.DataProcessor", return_value=mock_processor
        ) as mock_data_processor,
        patch("src.main.writer") as mock_writer,
    ):

        mock_csv_repo.get_connection.return_value = mock_conn
        mock_csv_repo.return_value = mock_repository

        mock_data_validator.return_value.duplicated_barcodes = duplicated_barcodes
        mock_data_validator.return_value.orders_without_barcodes = (
            orders_without_barcodes
        )
        mock_data_validator.return_value.orders_with_duplicated_barcodes = (
            orders_with_duplicated_barcodes
        )

        main.main()

    ## Validate that the mockers were called during to create the instances
    mock_csv_repo.assert_called_once_with(
        mock_args.orders, mock_args.barcodes, expected_conn
    )
    mock_file_validator.assert_called_once_with(mock_args.orders, mock_args.barcodes)
    mock_data_validator.assert_called_once_with(mock_repository)

    mock_data_processor.assert_called_once_with(
        mock_repository, mock_data_validator.return_value
    )

    ## Validate calls to the different steps of the process
    mock_file_validator.return_value.validate_files.assert_called_once()

    mock_writer.report_invalid_items.assert_called_once_with(
        duplicated_barcodes,
        orders_without_barcodes,
        orders_with_duplicated_barcodes,
    )

    orders_by_customer = mock_processor.get_orders_by_customer.return_value
    mock_writer.create_orders_by_customer_output.assert_called_once_with(
        orders_by_customer, mock_args.output
    )

    top5_customers = mock_processor.get_top5_customers.return_value
    mock_writer.report_top5_customers.assert_called_once_with(top5_customers)

    unused_barcodes_amount = mock_processor.get_unused_barcodes_amount.return_value
    mock_writer.report_unused_barcodes_amount.assert_called_once_with(
        unused_barcodes_amount
    )


def test_error_file_main(caplog, mock_args, mock_conn):

    error = "File not found"

    with caplog.at_level(logging.ERROR):
        with (
            patch("src.main.setup_logger"),
            patch("src.main.parse_arguments", return_value=mock_args),
            patch("src.main.CsvRepository") as mock_csv_repo,
            patch("src.main.FileValidator") as mock_file_validator,
            patch("src.main.DataValidator") as mock_data_validator,
            patch("src.main.DataProcessor", return_value=mock_processor),
            patch("src.main.sys.exit") as mock_exit,
            patch("src.main.writer") as mock_writer,
        ):
            mock_file_validator.return_value.validate_files.side_effect = ValueError(
                error
            )
            main.main()

    assert f"File validation error: {error}" in caplog.messages
    mock_exit.assert_called_once_with(1)

    ## Validate calls to the different steps of the process
    mock_file_validator.return_value.validate_files.assert_called_once()

    mock_writer.report_invalid_items.assert_not_called()
    mock_writer.create_orders_by_customer_output.assert_not_called()
    mock_writer.report_top5_customers.assert_not_called()
    mock_writer.report_unused_barcodes_amount.assert_not_called()


def test_processor_error_main(caplog, mock_args, mock_conn):

    error = "Query execution failed"

    mock_processor: MagicMock = MagicMock()
    mock_processor.get_orders_by_customer.side_effect = ProcessingError(error)

    with caplog.at_level(logging.ERROR):
        with (
            patch("src.main.setup_logger"),
            patch("src.main.parse_arguments", return_value=mock_args),
            patch("src.main.CsvRepository"),
            patch("src.main.FileValidator") as mock_file_validator,
            patch("src.main.DataValidator"),
            patch("src.main.DataProcessor", return_value=mock_processor),
            patch("src.main.sys.exit") as mock_exit,
            patch("src.main.writer") as mock_writer,
        ):
            main.main()

    assert f"Error processing data: {error}" in caplog.messages
    mock_exit.assert_called_once_with(1)

    # Validate calls to the different steps of the process
    mock_file_validator.return_value.validate_files.assert_called_once()

    mock_writer.report_invalid_items.assert_called_once()
    mock_processor.get_orders_by_customer.assert_called_once()

    mock_writer.create_orders_by_customer_output.assert_not_called()
    mock_writer.report_top5_customers.assert_not_called()
    mock_writer.report_unused_barcodes_amount.assert_not_called()


def test_output_error_validation_main(caplog, mock_args, mock_processor, mock_conn):
    error = "Failed to write output file"

    with caplog.at_level(logging.ERROR):
        with (
            patch("src.main.setup_logger"),
            patch("src.main.parse_arguments", return_value=mock_args),
            patch("src.main.CsvRepository"),
            patch("src.main.FileValidator") as mock_file_validator,
            patch("src.main.DataValidator"),
            patch(
                "src.main.DataProcessor", return_value=mock_processor
            ) as mock_data_processor,
            patch("src.main.sys.exit") as mock_exit,
            patch("src.main.writer") as mock_writer,
        ):
            mock_writer.create_orders_by_customer_output.side_effect = OutputError(
                error
            )
            main.main()

    assert f"Error writing output data: {error}" in caplog.messages
    mock_exit.assert_called_once_with(1)

    # Validate calls to the different steps of the process
    mock_file_validator.return_value.validate_files.assert_called_once()

    mock_writer.report_invalid_items.assert_called_once()
    mock_data_processor.return_value.get_orders_by_customer.assert_called_once()

    mock_writer.create_orders_by_customer_output.assert_called_once()
    mock_writer.report_top5_customers.assert_not_called()
    mock_writer.report_unused_barcodes_amount.assert_not_called()
