from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import hashlib, secrets


ph = PasswordHasher()

def hash_password(password: str):
    return ph.hash(password)



def verify_password(stored_hash: str, password: str):
    try:
        ph.verify(stored_hash, password)
    except VerifyMismatchError:
        return False  
    return True

def create_token():
    token = secrets.token_urlsafe(32)
    return token


def hash_token(token: str) -> str:
    token_byte = token.encode()
    token_hash = hashlib.sha256(token_byte).hexdigest()
    return token_hash