import csv
import json
import logging

from src.exceptions import OutputError

logger = logging.getLogger(__name__)


def report_invalid_items(
    duplicated_barcodes, orders_without_barcodes, orders_with_duplicated_barcodes
):
    for barcode in duplicated_barcodes:
        logger.warning(f"Duplicate barcode: {barcode}")
    for order_id in orders_without_barcodes:
        logger.warning(f"Order without barcodes: {order_id}")
    for order in orders_with_duplicated_barcodes:
        logger.warning(
            f"Order {order['order_id']} has a duplicated barcode: {order['barcode']}"
        )


def create_orders_by_customer_output(orders_by_customer, output_file: str):
    try:
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["customer_id", "order_id", "barcodes_ids"])
            for row in orders_by_customer:
                writer.writerow(
                    [
                        row["customer_id"],
                        row["order_id"],
                        json.dumps(row["barcodes_ids"]),
                    ]
                )
    except OSError as e:
        raise OutputError(f"Failed to write output file '{output_file}': {e}") from e


def report_top5_customers(top5_customers):
    if top5_customers:
        logger.info("Top 5 customers:")
        logger.info("'customer_id','tickets_amount'")
        for customer in top5_customers:
            logger.info(f"{customer['customer_id']}, {customer['tickets_amount']}")


def report_unused_barcodes_amount(unused_barcodes_amount):
    logger.info(f"Barcodes left: {unused_barcodes_amount}")
