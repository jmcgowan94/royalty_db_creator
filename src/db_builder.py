import os
import sqlite3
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
        accepted_ext = [".xlsx"]
        filtered_files = [
            f for f in files 
            if f.is_file() and 
            f.suffix.lower() in accepted_ext
        ]
        return sorted(filtered_files)
        
    def load_to_sqlite(self, db_name: str, table_name: str, files_list: list[Path]) -> None:
        db_path = self.parent_dir / "private" / "databases" / db_name
        with sqlite3.connect(db_path) as conn:
            logger.info(f"Connected to database: {db_name}")
            final_df = self.prep_import_package(files_list)
            final_df.to_sql(table_name, conn, if_exists="replace", index=False)
            logger.info(f"Wrote {len(final_df)} items to {db_name}")

    def prep_import_package(self, files_list: list[Path]) -> pd.DataFrame:
        final_dfs_list = []
        for f in files_list:
            logger.info(f"Processing file: {f.name}")
            raw_df = self.import_data(f)
            if raw_df is not None:
                cleaned_df = self.filter_df(raw_df)
                cleaned_df = self.add_period(cleaned_df, f)
                cleaned_df = self.add_metadata(cleaned_df)
                final_dfs_list.append(cleaned_df)
        final_df = pd.concat(final_dfs_list, ignore_index=True)
        final_df = self.clean_headers(final_df)
        final_df = self.clean_data(final_df)
        return final_df

    def import_data(self, filepath: Path) -> pd.DataFrame:
        logger.debug("Running import_data")
        if filepath.suffix.lower() == ".xlsx":
            logger.debug("Using XLSX Importer")
            df = pd.read_excel(filepath, header=7)
            return df
        else:
            logger.warning(f"Unaccepted file format {filepath.suffix.lower()}: {filepath.name}")

    def filter_df(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.debug("Running filter_df")
        orig_len = len(df)
        filtered_df = df.dropna(subset=["Income", "Units"], how="all")
        filtered_df = filtered_df[filtered_df["Sale Type"] != "TOTALS"]
        final_len = len(filtered_df)
        logger.debug(f"Dropped {orig_len - final_len} null rows")
        return filtered_df.copy()

    def add_period(self, df: pd.DataFrame, filepath: Path) -> pd.DataFrame:
        logger.debug("Running add_period")
        statement_period = filepath.stem[-7:]
        df["statement_period"] = statement_period
        return df

    def add_metadata(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.debug("Running add_metadata")
        df["year"] = df["statement_period"].str[:4]
        df["month"] = df["statement_period"].str[-2:]
        months_to_quarters = {
            "01": "Q1", "02": "Q1", "03": "Q1",
            "04": "Q2", "05": "Q2", "06": "Q2",
            "07": "Q3", "08": "Q3", "09": "Q3",
            "10": "Q4", "11": "Q4", "12": "Q4"
        }
        df["quarter"] = df["month"].map(months_to_quarters)
        quarters_to_semesters = {
            "Q1": "H1", "Q2": "H1",
            "Q3": "H2", "Q4": "H2"
        }
        df["semester"] = df["quarter"].map(quarters_to_semesters)
        return df

    def clean_headers(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.debug("Running clean_headers")
        df.columns = (
            df.columns.str.strip()
            .str.lower()
            .str.replace(" ", "_")
            .str.replace("/", "_")
            .str.replace("-", "_")
            .str.replace("__", "_")
        )
        return df

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.debug("Running clean_data")
        df["country_of_sale"] = (
            df["country_of_sale"]
            .str.upper()
            # Get rid of tabs characters
            .str.replace(r"(?i)_x000b_|\x0b", "", regex=True)
            .str.strip()
        )
        return df
