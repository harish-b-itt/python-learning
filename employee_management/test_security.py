from .core.security import (
    hash_password,
    verify_password
)

password = "Admin@123"

hashed = hash_password(password)

print("Hashed password:", hashed)

print(
    "Correct password:",
    verify_password("Admin@123", hashed)
)

print(
    "Wrong password:",
    verify_password("WrongPassword", hashed)
)
password = "Admin@123"

hash1 = hash_password(password)
hash2 = hash_password(password)

print("Hash 1:", hash1)
print("Hash 2:", hash2)

print("Are hashes equal?", hash1 == hash2)

print(verify_password(password, hash1))
print(verify_password(password, hash2))