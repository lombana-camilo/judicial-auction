import pytest
from cryptography.fernet import Fernet

from helpers.encryption import DocumentCipher, InvalidToken, MissingEncryptionKeyError

SECRET = b"%PDF-1.4 ... en contra de LUIS PEREZ, matricula 240-49361"


def new_key():
    return Fernet.generate_key().decode()


def test_round_trip_returns_the_original_bytes():
    cipher = DocumentCipher([new_key()])

    assert cipher.decrypt(cipher.encrypt(SECRET)) == SECRET


def test_stored_bytes_reveal_nothing_of_the_document():
    token = DocumentCipher([new_key()]).encrypt(SECRET)

    assert b"%PDF" not in token
    assert b"PEREZ" not in token
    assert b"240-49361" not in token


def test_a_modified_ciphertext_is_rejected_not_decrypted():
    cipher = DocumentCipher([new_key()])
    token = bytearray(cipher.encrypt(SECRET))
    token[40] ^= 1  # flip one bit

    with pytest.raises(InvalidToken):
        cipher.decrypt(bytes(token))


def test_the_wrong_key_cannot_decrypt():
    token = DocumentCipher([new_key()]).encrypt(SECRET)

    with pytest.raises(InvalidToken):
        DocumentCipher([new_key()]).decrypt(token)


def test_key_rotation_keeps_old_data_readable_then_moves_it_to_the_new_key():
    old, new = new_key(), new_key()
    token = DocumentCipher([old]).encrypt(SECRET)

    during_rotation = DocumentCipher([new, old])  # new key first: it encrypts, both decrypt
    assert during_rotation.decrypt(token) == SECRET
    rotated = during_rotation.rotate(token)

    assert DocumentCipher([new]).decrypt(rotated) == SECRET  # the old key can now be removed


def test_keys_come_from_the_environment(monkeypatch):
    old, new = new_key(), new_key()
    token = DocumentCipher([old]).encrypt(SECRET)
    monkeypatch.setenv("DOCUMENTS_ENCRYPTION_KEYS", f"{new}, {old}")

    assert DocumentCipher.from_env().decrypt(token) == SECRET


def test_a_missing_key_fails_loudly(monkeypatch):
    monkeypatch.delenv("DOCUMENTS_ENCRYPTION_KEYS", raising=False)

    with pytest.raises(MissingEncryptionKeyError):
        DocumentCipher.from_env()
