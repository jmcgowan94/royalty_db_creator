import os
from pathlib import Path

import pandas as pd

import logging

logger = logging.getLogger(__name__)

class DBBuilder:
    def __init__(self) -> None:
        self.parent_dir = Path(__file__).parent
        logger.info("Created DB Builder")

    def get_files(self) -> list[Path]:
        logger.info("Getting files")
        import_dir = self.parent_dir / "private" / "import"
        files = import_dir.iterdir()
        accepted_ext = [".xlsx",]
        filtered_files = [
            f for f in files 
            if f.is_file() and 
            f.suffix.lower() in accepted_ext
        ]
        return filtered_files
        
    def load_to_sqlite(self, db_name: str, files_list: list[Path]) -> None:
        logger.info(f"Preparing to import data to {db_name}")
        for f in files_list:
            logger.info(f"Processing file {f.name}")
            raw_df = pd.read_excel(f, header=7)
            filtered_df = self.filter_df(raw_df)

    def filter_df(self, df: pd.DataFrame) -> pd.DataFrame:
        orig_len = len(df)
        filtered_df = df.dropna(subset=["Income", "Units"], how="all")
        filtered_df = filtered_df[filtered_df["Sale Type"] != "TOTALS"]
        final_len = len(filtered_df)
        logger.debug(f"Dropped {orig_len - final_len} null rows")
