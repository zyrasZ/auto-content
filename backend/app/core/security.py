"""Cryptographic helpers: Fernet token encryption & HMAC-signed guest session tokens."""

import base64
import hashlib
import hmac
import secrets
import uuid

from cryptography.fernet import Fernet, InvalidToken


def _build_fernet(raw_key: str) -> Fernet:
    try:
        return Fernet(raw_key.encode("utf-8"))
    except Exception:
        # Derive a deterministic valid 32-byte Fernet key from non-Fernet dev strings.
        digest = hashlib.sha256(raw_key.encode("utf-8")).digest()
        return Fernet(base64.urlsafe_b64encode(digest))


class TokenCipher:
    """Encrypts and decrypts social access tokens at rest."""

    def __init__(self, key: str) -> None:
        self._fernet = _build_fernet(key)

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        try:
            return self._fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
        except InvalidToken as exc:
            raise ValueError("Unable to decrypt stored credential.") from exc


def sign_demo_session(workspace_id: uuid.UUID, secret: str) -> str:
    """Create `<workspace_uuid>.<hmac_hex>` token for guest workspace isolation."""
    payload = str(workspace_id)
    sig = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_demo_session(token: str | None, secret: str) -> uuid.UUID | None:
    """Validate HMAC signature and return workspace UUID, or None if invalid/tampered."""
    if not token or "." not in token:
        return None
    parts = token.strip().split(".", 1)
    if len(parts) != 2:
        return None
    payload, provided_sig = parts
    expected_sig = hmac.new(
        secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(provided_sig, expected_sig):
        return None
    try:
        return uuid.UUID(payload)
    except ValueError:
        return None


def sign_oauth_state(redirect_path: str, secret: str) -> str:
    """Sign OAuth state with nonce + HMAC to mitigate login CSRF."""
    nonce = secrets.token_urlsafe(12)
    payload = f"{nonce}:{redirect_path}"
    sig = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    encoded = base64.urlsafe_b64encode(payload.encode("utf-8")).decode("utf-8")
    return f"{encoded}.{sig}"


def verify_oauth_state(state: str, secret: str) -> str | None:
    if not state or "." not in state:
        return None
    encoded, provided_sig = state.split(".", 1)
    try:
        payload = base64.urlsafe_b64decode(encoded.encode("utf-8")).decode("utf-8")
    except Exception:
        return None
    expected_sig = hmac.new(
        secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(provided_sig, expected_sig):
        return None
    _, _, path = payload.partition(":")
    return path or "/projects"
