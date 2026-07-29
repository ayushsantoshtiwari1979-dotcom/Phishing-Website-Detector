import os
import base64

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

backend = default_backend()


def generate_key(password, salt):

    kdf = PBKDF2HMAC(

        algorithm=hashes.SHA256(),

        length=32,

        salt=salt,

        iterations=100000,

        backend=backend

    )

    return kdf.derive(password.encode())


def encrypt_file(file_path, password):

    salt = os.urandom(16)

    key = generate_key(password, salt)

    iv = os.urandom(16)

    cipher = Cipher(
        algorithms.AES(key),
        modes.CFB(iv),
        backend=backend
    )

    encryptor = cipher.encryptor()

    with open(file_path, "rb") as f:
        data = f.read()

    encrypted_data = encryptor.update(data) + encryptor.finalize()

    output_path = "encrypted/" + os.path.basename(file_path) + ".enc"

    with open(output_path, "wb") as f:

        f.write(salt)
        f.write(iv)
        f.write(encrypted_data)

    return output_path

def decrypt_file(file_path, password):

    with open(file_path, "rb") as f:
        salt = f.read(16)
        iv = f.read(16)
        encrypted_data = f.read()

    key = generate_key(password, salt)

    cipher = Cipher(
        algorithms.AES(key),
        modes.CFB(iv),
        backend=backend
    )

    decryptor = cipher.decryptor()

    decrypted_data = decryptor.update(encrypted_data) + decryptor.finalize()

    os.makedirs("decrypted", exist_ok=True)

    filename = os.path.basename(file_path).replace(".enc", "")

    output_path = os.path.join("decrypted", filename)

    with open(output_path, "wb") as f:
        f.write(decrypted_data)

    return output_path