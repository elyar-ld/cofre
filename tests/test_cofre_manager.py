"""Tests for cofre.cofre_manager."""

import pytest
from cryptography.fernet import InvalidToken
from cofre.cofre_manager import CofreManager


@pytest.fixture
def manager(tmp_path):
    """CofreManager pointing to a temporary directory."""
    return CofreManager(
        cofre_file=str(tmp_path / "vault.dat"),
        salt_file=str(tmp_path / "salt.dat"),
    )


def test_init_creates_files(manager):
    manager.init_cofre("masterpass")
    assert manager.cofre_file.exists()
    assert manager.salt_file.exists()


def test_init_is_idempotent(manager):
    manager.init_cofre("pass1")
    mtime = manager.salt_file.stat().st_mtime
    manager.init_cofre("pass2")  # should NOT overwrite
    assert manager.salt_file.stat().st_mtime == mtime


def test_load_correct_password(manager):
    manager.init_cofre("correct")
    data, fernet = manager.load_cofre("correct")
    assert isinstance(data, dict)
    assert fernet is not None


def test_load_wrong_password_raises(manager):
    manager.init_cofre("correct")
    with pytest.raises(InvalidToken):
        manager.load_cofre("wrong")


def test_save_and_reload(manager):
    manager.init_cofre("pass")
    data, fernet = manager.load_cofre("pass")
    data["github"] = {"username": "user", "password": "secret"}
    manager.save_cofre(data, fernet)

    reloaded, _ = manager.load_cofre("pass")
    assert reloaded["github"]["username"] == "user"
    assert reloaded["github"]["password"] == "secret"


def test_change_master_password(manager):
    manager.init_cofre("old")
    data, _ = manager.load_cofre("old")
    data["service"] = {"username": "u", "password": "p"}

    manager.change_master_password(data, "old", "new")

    # Old password no longer works
    with pytest.raises(InvalidToken):
        manager.load_cofre("old")

    # New password works and data is preserved
    reloaded, _ = manager.load_cofre("new")
    assert reloaded["service"]["password"] == "p"


def test_change_master_wrong_old_password_raises(manager):
    manager.init_cofre("correct")
    data, _ = manager.load_cofre("correct")
    with pytest.raises(InvalidToken):
        manager.change_master_password(data, "wrongold", "newpass")
