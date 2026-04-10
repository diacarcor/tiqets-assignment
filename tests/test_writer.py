import csv
import logging
import pytest

from src.exceptions import OutputError
import src.writer as writer


def test_report_invalid_items_all(caplog):
    duplicated_barcode_1 = "1111"
    duplicated_barcode_2 = "1112"

    order_without_barcode_1 = "10"
    order_without_barcode_2 = "20"

    order_with_duplicated_barcodes = {"order_id": "15", "barcode": "1111"}

    with caplog.at_level(logging.WARNING):
        writer.report_invalid_items(
            {duplicated_barcode_1, duplicated_barcode_2},
            {order_without_barcode_1, order_without_barcode_2},
            [order_with_duplicated_barcodes],
        )

    assert f"Duplicate barcode: {duplicated_barcode_1}" in caplog.text
    assert f"Duplicate barcode: {duplicated_barcode_2}" in caplog.text
    assert f"Order without barcodes: {order_without_barcode_1}" in caplog.text
    assert f"Order without barcodes: {order_without_barcode_2}" in caplog.text
    assert (
        f"Order {order_with_duplicated_barcodes['order_id']} has a duplicated barcode: "
        f"{order_with_duplicated_barcodes['barcode']}"
    )


@pytest.mark.parametrize(
    (
        "duplicated_barcodes",
        "orders_without_barcodes",
        "orders_with_duplicated_barcodes",
        "expected_logs",
        "absent_logs",
    ),
    [
        (
            {"111"},
            {},
            [],
            ["Duplicate barcode: 111"],
            ["Order without barcodes:", "has a duplicated barcode:"],
        ),
        (
            {},
            {"14"},
            [],
            ["Order without barcodes: 14"],
            ["Duplicate barcode:", "has a duplicated barcode:"],
        ),
        (
            {},
            {},
            [{"order_id": "15", "barcode": "1111"}],
            ["Order 15 has a duplicated barcode: 111"],
            ["Duplicate barcode:", "Order without barcodes::"],
        ),
    ],
)
def test_report_invalid_items(
    caplog,
    duplicated_barcodes,
    orders_without_barcodes,
    orders_with_duplicated_barcodes,
    expected_logs,
    absent_logs,
):
    with caplog.at_level(logging.WARNING):
        writer.report_invalid_items(
            duplicated_barcodes,
            orders_without_barcodes,
            orders_with_duplicated_barcodes,
        )

    for message in expected_logs:
        assert message in caplog.text
    for message in absent_logs:
        assert message not in caplog.text


def test_create_orders_by_customer_output(tmp_path):
    orders_by_customer = [
        {"customer_id": "1", "order_id": "10", "barcodes_ids": ["1112", "1114"]},
        {"customer_id": "1", "order_id": "11", "barcodes_ids": ["1111"]},
        {"customer_id": "2", "order_id": "20", "barcodes_ids": ["1116"]},
    ]

    output_file = tmp_path / "output.csv"
    writer.create_orders_by_customer_output(orders_by_customer, str(output_file))

    rows = list(csv.reader(output_file.open(encoding="utf-8")))

    assert rows[0] == ["customer_id", "order_id", "barcodes_ids"]
    assert rows[1] == ["1", "10", '["1112", "1114"]']
    assert rows[2] == ["1", "11", '["1111"]']
    assert rows[3] == ["2", "20", '["1116"]']


def test_error_create_orders_by_customer_output():
    orders_by_customer = [
        {"customer_id": "1", "order_id": "10", "barcodes_ids": ["1112", "1114"]},
        {"customer_id": "1", "order_id": "11", "barcodes_ids": ["1111"]},
        {"customer_id": "2", "order_id": "20", "barcodes_ids": ["1116"]},
    ]

    output_file = "test_data/output.csv"

    with pytest.raises(
        OutputError, match="Failed to write output file 'test_data/output.csv'"
    ):
        writer.create_orders_by_customer_output(orders_by_customer, str(output_file))


def test_report_top5_customers(caplog):
    top5_customers = [
        {"customer_id": "1", "tickets_amount": 5},
        {"customer_id": "2", "tickets_amount": 4},
        {"customer_id": "3", "tickets_amount": 3},
        {"customer_id": "4", "tickets_amount": 3},
        {"customer_id": "5", "tickets_amount": 2},
    ]

    with caplog.at_level(logging.INFO):
        writer.report_top5_customers(top5_customers)

    assert "Top 5 customers:" in caplog.messages
    assert "'customer_id','tickets_amount'" in caplog.messages

    for customer in top5_customers:
        assert (
            f"{customer['customer_id']}, {customer['tickets_amount']}"
            in caplog.messages
        )


def test_report_top5_customers(caplog):
    top5_customers = [
        {"customer_id": "1", "tickets_amount": 5},
        {"customer_id": "2", "tickets_amount": 4},
        {"customer_id": "3", "tickets_amount": 3},
        {"customer_id": "4", "tickets_amount": 3},
        {"customer_id": "5", "tickets_amount": 2},
    ]

    with caplog.at_level(logging.INFO):
        writer.report_top5_customers(top5_customers)

    assert "Top 5 customers:" in caplog.messages
    assert "'customer_id','tickets_amount'" in caplog.messages

    for customer in top5_customers:
        assert (
            f"{customer['customer_id']}, {customer['tickets_amount']}"
            in caplog.messages
        )


def test_empty_report_top5_customers(caplog):
    top5_customers = []

    with caplog.at_level(logging.INFO):
        writer.report_top5_customers(top5_customers)

    assert not caplog.messages


def test_report_unused_barcodes_amount(caplog):
    unused_barcodes_amount = 100
    with caplog.at_level(logging.INFO):
        writer.report_unused_barcodes_amount(unused_barcodes_amount)

    assert f"Barcodes left: {unused_barcodes_amount}" in caplog.messages
