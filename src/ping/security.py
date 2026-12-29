from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import hashlib, secrets

from urllib.parse import urlsplit
from ipaddress import ip_address
import socket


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


# url safety check
def is_safe_url(url: str) -> bool:
    try:
        parts = urlsplit(url)

        if parts.scheme not in ("http", "https"):
            return False
        if not parts.hostname:
            return False
        if parts.port not in (None, 80, 443):
            return False

        results = socket.getaddrinfo(parts.hostname, None)

        for result in results:
            address = ip_address(result[4][0])
            if not address.is_global or address.is_multicast:
                return False
    
        return True
    except (ValueError, OSError):
        return False
