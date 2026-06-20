from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.logging_config import configure_logging
from app.services.sample_data_service import create_sample_data


def main() -> None:
    configure_logging()
    result = create_sample_data()
    print("Sample data created")
    for path in result["documents"] + result["inputs"]:
        print(path)


if __name__ == "__main__":
    main()

