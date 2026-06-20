from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.logging_config import configure_logging
from app.services.ingestion_service import run_ingestion


def main() -> None:
    configure_logging()
    result = run_ingestion()
    print(result.model_dump())


if __name__ == "__main__":
    main()

