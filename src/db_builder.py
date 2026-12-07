import os
from pathlib import Path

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

    def match_file_formats(self, files_list: list[Path]):
        pass
