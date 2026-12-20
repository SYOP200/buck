from __future__ import annotations

import base64
import hashlib
import os


def derive_key(passphrase: str) -> bytes:
    return base64.urlsafe_b64encode(hashlib.sha256(passphrase.encode()).digest())


def encrypt_config(contents: str, passphrase: str) -> bytes:
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:
        raise RuntimeError("cryptography is required for encrypted configuration") from exc
    return Fernet(derive_key(passphrase)).encrypt(contents.encode())


def decrypt_config(contents: bytes, passphrase: str) -> str:
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:
        raise RuntimeError("cryptography is required for encrypted configuration") from exc
    return Fernet(derive_key(passphrase)).decrypt(contents).decode()
