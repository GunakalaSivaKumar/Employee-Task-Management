
import bcrypt


# Convert normal password into a secure hash
def hash_password(password):

    password_bytes = password.encode("utf-8")

    hashed_password = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed_password.decode("utf-8")


# Verify entered password with stored hash
def verify_password(password, stored_hash):

    password_bytes = password.encode("utf-8")

    hashed_bytes = stored_hash.encode("utf-8")

    return bcrypt.checkpw(password_bytes, hashed_bytes)
