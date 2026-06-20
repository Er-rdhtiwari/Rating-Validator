from pathlib import Path


SUPPORTED_EXTENSIONS = {".md", ".txt"}


def load_documents(directory: Path) -> list[tuple[Path, str]]:
    if not directory.exists():
        raise FileNotFoundError(f"Document directory does not exist: {directory}")

    documents: list[tuple[Path, str]] = []
    for path in sorted(directory.iterdir()):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            text = path.read_text(encoding="utf-8")
            if text.strip():
                documents.append((path, text))

    if not documents:
        raise FileNotFoundError(f"No markdown/text documents found in {directory}")
    return documents

