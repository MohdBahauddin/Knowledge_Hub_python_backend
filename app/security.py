from pydoc import plainpager

from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def hash_password(password: str):
    return password_hash.hash(password)

def verify_password(plain_pasword: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_pasword, hashed_password)