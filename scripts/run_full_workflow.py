from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.logging_config import configure_logging
from app.services.workflow_service import run_full_workflow


def main() -> None:
    configure_logging()
    result = run_full_workflow()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

