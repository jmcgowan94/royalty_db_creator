import logging

from logger import setup_logging
import db_builder

logger = logging.getLogger(__name__)

def main():
    setup_logging()
    builder = db_builder.DBBuilder()
    


if __name__ == "__main__":
    main()
