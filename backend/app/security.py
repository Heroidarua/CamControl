import os
from cryptography.fernet import Fernet, InvalidToken

_KEY = os.getenv("CAMCONTROL_ENCRYPTION_KEY")
if not _KEY:
    raise RuntimeError("CAMCONTROL_ENCRYPTION_KEY é obrigatória. Gere uma chave Fernet e configure-a no ambiente.")
try:
    _cipher = Fernet(_KEY.encode())
except Exception as exc:
    raise RuntimeError("CAMCONTROL_ENCRYPTION_KEY inválida. Gere com Fernet.generate_key().") from exc

def encrypt_secret(value: str) -> str:
    return _cipher.encrypt(value.encode()).decode()

def decrypt_secret(value: str) -> str:
    try:
        return _cipher.decrypt(value.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Não foi possível descriptografar a credencial") from exc
