import re
from pathlib import Path

from app.schemas.documents import DocumentChunk


def infer_document_type(path: Path) -> str:
    name = path.stem.lower()
    if name.startswith("hld"):
        return "HLD"
    if name.startswith("lld"):
        return "LLD"
    if "rating" in name:
        return "RATING_RULES"
    return "UNKNOWN"


def infer_metadata(text: str, path: Path, section: str) -> dict[str, str | None]:
    lower = text.lower()

    def present(options: list[str]) -> str | None:
        for option in options:
            if option.lower() in lower:
                return option
        return None

    service_type = present(["VOICE", "SMS", "DATA"])
    source_country = present(["UK", "Japan", "India", "Germany", "France", "China", "Singapore"])
    destination_country = None
    for country in ["India", "China", "UK", "Japan", "Germany", "France", "Singapore"]:
        if re.search(rf"\bto\s+{country}\b", text, flags=re.IGNORECASE):
            destination_country = country
            break
    zone = present(["Zone 1", "Zone 2"])
    bundle = present(["VOICE100", "SMS50", "DATA1GB"])

    return {
        "document_name": path.name,
        "document_type": infer_document_type(path),
        "section": section,
        "service_type": service_type,
        "source_country": source_country,
        "destination_country": destination_country,
        "zone": zone,
        "bundle": bundle,
    }


def chunk_document(path: Path, text: str, max_chars: int = 900) -> list[DocumentChunk]:
    sections = re.split(r"(?m)^##\s+", text)
    chunks: list[DocumentChunk] = []

    for section_index, raw_section in enumerate(sections):
        section_text = raw_section.strip()
        if not section_text:
            continue
        lines = section_text.splitlines()
        if len(lines) == 1 and lines[0].lstrip().startswith("#"):
            continue
        section_title = lines[0].strip("# ").strip() if lines else path.stem
        body = "\n".join(lines).strip()

        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        current = ""
        chunk_index = 0
        for paragraph in paragraphs:
            if current and len(current) + len(paragraph) + 2 > max_chars:
                chunk_id = f"{path.stem}-{section_index}-{chunk_index}"
                chunks.append(
                    DocumentChunk(
                        id=chunk_id,
                        text=current,
                        metadata=infer_metadata(current, path, section_title),
                    )
                )
                current = paragraph
                chunk_index += 1
            else:
                current = f"{current}\n\n{paragraph}".strip()
        if current:
            chunk_id = f"{path.stem}-{section_index}-{chunk_index}"
            chunks.append(
                DocumentChunk(
                    id=chunk_id,
                    text=current,
                    metadata=infer_metadata(current, path, section_title),
                )
            )

    return chunks
