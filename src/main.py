import argparse
import logging
import sys

from src.exceptions import OutputError, ProcessingError
from src.processor import DataProcessor
from src.validators.data_validator import DataValidator
from src.validators.file_validator import FileValidator
from src.repositories.csv_repository import CsvRepository
import src.writer as writer

logger = logging.getLogger(__name__)


def setup_logger():
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout
    )


def parse_arguments():
    parser = argparse.ArgumentParser(description="Tiqets voucher processor")
    parser.add_argument("--barcodes", required=True, help="Path to barcodes CSV file")
    parser.add_argument("--orders", required=True, help="Path to orders CSV file")
    parser.add_argument("--output", required=True, help="Path to output CSV file")
    args = parser.parse_args()
    return args


def main():
    setup_logger()
    args = parse_arguments()

    with CsvRepository.get_connection() as conn:
        repository = CsvRepository(args.orders, args.barcodes, conn)
        file_validator = FileValidator(args.orders, args.barcodes)
        data_validator = DataValidator(repository)
        data_processor = DataProcessor(repository, data_validator)

        try:
            file_validator.validate_files()

            writer.report_invalid_items(
                data_validator.duplicated_barcodes,
                data_validator.orders_without_barcodes,
                data_validator.orders_with_duplicated_barcodes,
            )
            writer.create_orders_by_customer_output(
                data_processor.get_orders_by_customer(), args.output
            )
            writer.report_top5_customers(data_processor.get_top5_customers())
            writer.report_unused_barcodes_amount(
                data_processor.get_unused_barcodes_amount()
            )

        except ValueError as e:
            logger.error(f"File validation error: {e}")
            sys.exit(1)
        except ProcessingError as e:
            logger.error(f"Error processing data: {e}")
            sys.exit(1)
        except OutputError as e:
            logger.error(f"Error writing output data: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
