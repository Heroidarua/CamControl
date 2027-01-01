import os
from cryptography.fernet import Fernet, InvalidToken

_KEY = os.getenv("CAMCONTROL_ENCRYPTION_KEY")
if not _KEY:
    _KEY = Fernet.generate_key().decode()  # Development only; changes on restart.
_cipher = Fernet(_KEY.encode())

def encrypt_secret(value: str) -> str:
    return _cipher.encrypt(value.encode()).decode()

def decrypt_secret(value: str) -> str:
    try:
        return _cipher.decrypt(value.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Não foi possível descriptografar a credencial") from exc
