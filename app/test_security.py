from app.security import hash_password, verify_password

hashed = hash_password("abcd12345")

print(verify_password("abcd12345", hashed))
print(verify_password("wrongpassword", hashed))