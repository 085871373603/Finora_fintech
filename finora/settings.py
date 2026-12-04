"""Non-secret app settings stored in the app's private data directory."""
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .security import validate_api_base_url, validate_client_id


class SettingsStore:
    """Persist only API URL and public client identifier, never credentials."""

    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self.path = self.directory / "connection.json"

    def load(self) -> dict[str, str]:
        if not self.path.exists():
            return {"api_base_url": "", "client_id": ""}
        try:
            payload: Any = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Invalid settings shape")
            url = payload.get("api_base_url", "")
            client_id = payload.get("client_id", "")
            if not isinstance(url, str) or not isinstance(client_id, str):
                raise ValueError("Invalid settings values")
            if url:
                url = validate_api_base_url(url)
            client_id = validate_client_id(client_id)
            return {"api_base_url": url, "client_id": client_id}
        except (OSError, ValueError, UnicodeError):
            # Corrupt or outdated settings must not prevent app startup.
            return {"api_base_url": "", "client_id": ""}

    def save(self, api_base_url: str, client_id: str) -> dict[str, str]:
        url = validate_api_base_url(api_base_url)
        safe_client_id = validate_client_id(client_id)
        self.directory.mkdir(parents=True, exist_ok=True)
        payload = {"api_base_url": url, "client_id": safe_client_id}
        fd, temp_name = tempfile.mkstemp(prefix=".connection-", suffix=".tmp", dir=self.directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            try:
                os.chmod(temp_name, 0o600)
            except OSError:
                # Android app-private storage is already protected by sandboxing.
                pass
            os.replace(temp_name, self.path)
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        return payload
