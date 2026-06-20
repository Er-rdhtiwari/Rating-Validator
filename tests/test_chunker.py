from pathlib import Path

from app.core.chunker import chunk_document


def test_chunker_creates_metadata() -> None:
    text = """# Rating Rules

## Voice
Voice call from UK to India costs 0.50 GBP per minute. VOICE100 applies.
"""
    chunks = chunk_document(Path("rating_rules.md"), text)

    assert chunks
    assert chunks[0].metadata["document_name"] == "rating_rules.md"
    assert chunks[0].metadata["service_type"] == "VOICE"
    assert chunks[0].metadata["source_country"] == "UK"
    assert chunks[0].metadata["destination_country"] == "India"
    assert chunks[0].metadata["bundle"] == "VOICE100"

