import os
import json
from pathlib import Path
from typing import Dict, Any, Tuple

from cryptography.fernet import Fernet, InvalidToken

from .crypto_utils import get_fernet


def _default_data_dir() -> Path:
    """Returns ~/.cofre/, creating it if necessary."""
    path = Path.home() / ".cofre"
    path.mkdir(exist_ok=True)
    return path


class CofreManager:
    def __init__(
        self,
        cofre_file: str | None = None,
        salt_file: str | None = None,
    ):
        data_dir = _default_data_dir()
        self.cofre_file = Path(cofre_file) if cofre_file else data_dir / "vault.dat"
        self.salt_file = Path(salt_file) if salt_file else data_dir / "salt.dat"

    def init_cofre(self, password: str) -> None:
        """Create vault and salt files if they don't exist yet."""
        if not self.salt_file.exists():
            salt = os.urandom(16)
            self.salt_file.write_bytes(salt)
            fernet = get_fernet(password, salt)
            encrypted = fernet.encrypt(json.dumps({}).encode())
            self.cofre_file.write_bytes(encrypted)

    def load_cofre(self, password: str) -> Tuple[Dict[str, Any], Fernet]:
        """Decrypt and load vault. Raises InvalidToken on wrong password."""
        salt = self.salt_file.read_bytes()
        fernet = get_fernet(password, salt)
        encrypted = self.cofre_file.read_bytes()
        decrypted = fernet.decrypt(encrypted)  # raises InvalidToken if wrong
        return json.loads(decrypted), fernet

    def save_cofre(self, data: Dict[str, Any], fernet: Fernet) -> None:
        """Encrypt and persist vault data."""
        encrypted = fernet.encrypt(json.dumps(data).encode())
        self.cofre_file.write_bytes(encrypted)

    def change_master_password(
        self,
        data: Dict[str, Any],
        old_password: str,
        new_password: str,
    ) -> None:
        """Re-encrypt vault with a new master password after verifying the old one."""
        # Verify old password is correct before proceeding
        salt = self.salt_file.read_bytes()
        old_fernet = get_fernet(old_password, salt)
        encrypted = self.cofre_file.read_bytes()
        old_fernet.decrypt(encrypted)  # raises InvalidToken if wrong password

        # Re-encrypt with new password and fresh salt
        new_salt = os.urandom(16)
        new_fernet = get_fernet(new_password, new_salt)
        self.cofre_file.write_bytes(new_fernet.encrypt(json.dumps(data).encode()))
        self.salt_file.write_bytes(new_salt)
