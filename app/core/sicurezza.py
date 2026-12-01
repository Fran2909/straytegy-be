from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()

def calcola_hash(password: str) -> str:
    return password_hash.hash(password)

def password_giusta(password: str, impronta: str) -> bool:
    return password_hash.verify(password,impronta)