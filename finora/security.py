"""Input validation and security policy for API configuration."""
from urllib.parse import urlsplit, urlunsplit


class ConfigurationError(ValueError):
    """Raised when an API configuration is unsafe or malformed."""


def validate_api_base_url(value: str) -> str:
    """Return a normalized HTTPS API URL or raise ConfigurationError.

    Plain HTTP is intentionally rejected, including localhost. Use a local
    HTTPS development endpoint/tunnel when testing from a mobile device.
    """
    raw = (value or "").strip()
    if not raw:
        raise ConfigurationError("Masukkan alamat API terlebih dahulu.")
    if len(raw) > 240:
        raise ConfigurationError("Alamat API terlalu panjang.")
    if any(ch.isspace() for ch in raw):
        raise ConfigurationError("Alamat API tidak boleh mengandung spasi.")

    try:
        parts = urlsplit(raw)
        # Accessing .port also validates malformed port numbers.
        _ = parts.port
    except ValueError as exc:
        raise ConfigurationError("Format alamat API tidak valid.") from exc

    if parts.scheme.lower() != "https":
        raise ConfigurationError("Koneksi wajib menggunakan HTTPS yang valid.")
    if not parts.hostname:
        raise ConfigurationError("Alamat API harus memiliki nama host.")
    if parts.username or parts.password:
        raise ConfigurationError("Jangan masukkan kredensial ke dalam URL.")
    if parts.query or parts.fragment:
        raise ConfigurationError("URL API tidak boleh berisi query atau fragment.")

    # Normalize scheme and remove trailing slash; preserve optional API path.
    path = parts.path.rstrip("/")
    return urlunsplit(("https", parts.netloc, path, "", ""))


def validate_client_id(value: str) -> str:
    client_id = (value or "").strip()
    if len(client_id) > 120:
        raise ConfigurationError("Client ID maksimal 120 karakter.")
    if any(ord(ch) < 32 for ch in client_id):
        raise ConfigurationError("Client ID mengandung karakter yang tidak valid.")
    return client_id
