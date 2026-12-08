import logging

from logger import setup_logging
import db_builder
import private.user_config

logger = logging.getLogger(__name__)
client = private.user_config.user_config["client_code"].lower()

def main():
    setup_logging(level=logging.DEBUG)
    builder = db_builder.DBBuilder()
    files_list = builder.get_files()
    builder.load_to_sqlite(f"{client}_data_20261208.db", "income", files_list)


if __name__ == "__main__":
    main()
