from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings


BASE_URL = "http://127.0.0.1:8000"

ENDPOINTS = [
    ("GET", "/health"),
    ("POST", "/sample-data/create"),
    ("POST", "/documents/index"),
    ("POST", "/workflow/run-full"),
    ("GET", "/outputs"),
]


class ApiSmokeFailure(Exception):
    pass


def _safe_error(exc: Exception) -> str:
    name = exc.__class__.__name__
    message = str(exc)
    if "api_key" in message.lower() or "authorization" in message.lower():
        return f"{name}: OpenAI authentication failed. Check OPENAI_API_KEY in .env."
    return f"{name}: {message}"


def _validate_payload(method: str, path: str, payload: dict[str, Any]) -> None:
    if path == "/health":
        if payload.get("status") != "ok":
            raise ApiSmokeFailure("/health did not return status=ok")
        if payload.get("ai_provider") != "openai":
            raise ApiSmokeFailure("/health did not report ai_provider=openai")
    elif path == "/documents/index":
        if payload.get("status") != "indexed" or payload.get("chunks_indexed", 0) <= 0:
            raise ApiSmokeFailure("/documents/index did not index chunks")
    elif path == "/workflow/run-full":
        if payload.get("status") != "completed":
            raise ApiSmokeFailure("/workflow/run-full did not complete")
        if payload.get("retrieved_chunks", 0) <= 0:
            raise ApiSmokeFailure("/workflow/run-full returned no retrieved chunks")
    elif path == "/outputs":
        names = {item["name"] for item in payload.get("files", [])}
        required = {
            "generated_scope.csv",
            "generated_scope.json",
            "generated_stp.csv",
            "generated_stp.xlsx",
            "generated_scripts.txt",
            "exit_report.md",
            "exit_report.json",
        }
        missing = required - names
        if missing:
            raise ApiSmokeFailure(f"/outputs missing files: {sorted(missing)}")
    elif path == "/sample-data/create":
        if not payload.get("documents") or not payload.get("inputs"):
            raise ApiSmokeFailure("/sample-data/create did not report created files")


def main() -> int:
    load_dotenv()
    settings = Settings()
    if settings.ai_provider.lower() != "openai":
        print("API OPENAI SMOKE TEST: FAIL")
        print("AI_PROVIDER must be openai. Start FastAPI with OpenAI Mode enabled.")
        return 1

    try:
        with httpx.Client(base_url=BASE_URL, timeout=120) as client:
            for method, path in ENDPOINTS:
                response = client.request(method, path)
                if response.status_code >= 400:
                    raise ApiSmokeFailure(
                        f"{method} {path} returned HTTP {response.status_code}: "
                        f"{response.text[:500]}"
                    )
                payload = response.json()
                _validate_payload(method, path, payload)
                print(f"{method} {path}: PASS")

        print("\nAPI OPENAI SMOKE TEST: PASS")
        return 0
    except httpx.ConnectError:
        print("\nAPI OPENAI SMOKE TEST: FAIL")
        print(f"FastAPI is not reachable at {BASE_URL}. Start it before running this script.")
        return 1
    except json.JSONDecodeError as exc:
        print("\nAPI OPENAI SMOKE TEST: FAIL")
        print(f"Invalid JSON response: {exc}")
        return 1
    except Exception as exc:
        print("\nAPI OPENAI SMOKE TEST: FAIL")
        print(_safe_error(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
