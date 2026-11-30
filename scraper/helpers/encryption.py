"""Encryption at rest for documents that carry personal data.

Fernet (from the `cryptography` package) is authenticated encryption: AES-128-CBC for
confidentiality plus HMAC-SHA256, so a modified ciphertext fails to decrypt instead of
returning garbage. Keys come from DOCUMENTS_ENCRYPTION_KEYS, a comma-separated list:
the first key encrypts, every key can decrypt. To rotate, put a new key first, run
rotate() over the stored data, then drop the old key.
"""

import os
import sys

from cryptography.fernet import Fernet, InvalidToken, MultiFernet

ENV_VAR = "DOCUMENTS_ENCRYPTION_KEYS"


class MissingEncryptionKeyError(RuntimeError):
    pass


class DocumentCipher:
    def __init__(self, keys: list[str]):
        if not keys:
            raise MissingEncryptionKeyError(
                f"{ENV_VAR} is not set. Generate a key with: python -m helpers.encryption"
            )
        self._fernet = MultiFernet([Fernet(key.encode()) for key in keys])

    @classmethod
    def from_env(cls) -> "DocumentCipher":
        raw = os.getenv(ENV_VAR, "")
        return cls([key.strip() for key in raw.split(",") if key.strip()])

    def encrypt(self, data: bytes) -> bytes:
        return self._fernet.encrypt(data)

    def decrypt(self, token: bytes) -> bytes:
        """Raises cryptography.fernet.InvalidToken if the data was altered or the key is wrong."""
        return self._fernet.decrypt(token)

    def rotate(self, token: bytes) -> bytes:
        """Re-encrypt with the current first key, keeping the original timestamp."""
        return self._fernet.rotate(token)


__all__ = ["DocumentCipher", "InvalidToken", "MissingEncryptionKeyError", "ENV_VAR"]


if __name__ == "__main__":
    # python -m helpers.encryption → prints a new key for DOCUMENTS_ENCRYPTION_KEYS
    sys.stdout.write(Fernet.generate_key().decode() + "\n")
