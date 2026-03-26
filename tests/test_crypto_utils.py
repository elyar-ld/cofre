"""Tests for cofre.crypto_utils."""

import pytest
from cofre.crypto_utils import derive_key, get_fernet


def test_derive_key_returns_bytes():
    key = derive_key("mypassword", b"saltsalt")
    assert isinstance(key, bytes)


def test_derive_key_deterministic():
    k1 = derive_key("abc", b"12345678")
    k2 = derive_key("abc", b"12345678")
    assert k1 == k2


def test_derive_key_sensitive_to_password():
    k1 = derive_key("password1", b"saltsalt")
    k2 = derive_key("password2", b"saltsalt")
    assert k1 != k2


def test_derive_key_sensitive_to_salt():
    k1 = derive_key("password", b"saltsalt")
    k2 = derive_key("password", b"SALTSALT")
    assert k1 != k2


def test_get_fernet_encrypt_decrypt():
    fernet = get_fernet("secret", b"randomsalt")
    plaintext = b"hello world"
    token = fernet.encrypt(plaintext)
    assert fernet.decrypt(token) == plaintext
