
from password import hash_password, verify_password

# Original password
password = "Demo@12345"

# Generate hash
hashed_password = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed_password)

# Verify correct password
if verify_password("Demo@12345", hashed_password):
    print("Correct password verified!")
else:
    print("Incorrect password!")

# Verify incorrect password
if verify_password("WrongPassword", hashed_password):
    print("Correct password verified!")
else:
    print("Wrong password rejected!")
