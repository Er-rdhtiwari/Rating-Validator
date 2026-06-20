from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.vector_store import QdrantVectorStore
from app.logging_config import configure_logging


def main() -> None:
    configure_logging()
    deleted = QdrantVectorStore().delete_collection()
    print("Deleted rating_validator_docs collection" if deleted else "Collection did not exist")


if __name__ == "__main__":
    main()

