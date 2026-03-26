import base64
import hashlib
from cryptography.fernet import Fernet

def derive_key(password: str, salt: bytes) -> bytes:
    kdf = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode(),
        salt,
        100000
    )
    return base64.urlsafe_b64encode(kdf)

def get_fernet(password: str, salt: bytes) -> Fernet:
    key = derive_key(password, salt)
    return Fernet(key)
