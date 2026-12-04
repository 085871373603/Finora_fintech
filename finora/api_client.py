"""HTTPS-only API adapter. The mobile application never connects to MySQL."""
from dataclasses import dataclass
from typing import Optional

import requests

from .security import validate_api_base_url, validate_client_id


@dataclass(frozen=True)
class HealthResult:
    ok: bool
    status_code: int
    message: str


class FinoraAPIClient:
    def __init__(self, timeout: tuple[float, float] = (5.0, 10.0)):
        self.timeout = timeout

    def check_health(
        self,
        api_base_url: str,
        client_id: str = "",
        access_token: Optional[str] = None,
    ) -> HealthResult:
        base_url = validate_api_base_url(api_base_url)
        safe_client_id = validate_client_id(client_id)
        headers = {
            "Accept": "application/json",
            "User-Agent": "Finora-Mobile/1.0",
        }
        if safe_client_id:
            headers["X-Client-ID"] = safe_client_id
        token = (access_token or "").strip()
        if token:
            if len(token) > 4096 or any(ch.isspace() for ch in token):
                raise ValueError("Token tidak valid.")
            headers["Authorization"] = f"Bearer {token}"

        response = requests.get(
            f"{base_url}/health",
            headers=headers,
            timeout=self.timeout,
            verify=True,
            allow_redirects=False,
        )
        if 300 <= response.status_code < 400:
            raise ConnectionError("Server mengarahkan ulang koneksi. Periksa URL API.")
        if not response.ok:
            raise ConnectionError(f"Server merespons HTTP {response.status_code}.")
        return HealthResult(True, response.status_code, "Endpoint API merespons dengan baik.")
