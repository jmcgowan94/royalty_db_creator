import logging

from logger import setup_logging
import db_builder

logger = logging.getLogger(__name__)

def main():
    setup_logging(level=logging.DEBUG)
    builder = db_builder.DBBuilder()
    files_list = builder.get_files()
    builder.load_to_sqlite("rhr_test_data.db",files_list)


if __name__ == "__main__":
    main()
