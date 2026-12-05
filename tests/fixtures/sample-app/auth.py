import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
token = jwt.encode({"sub": "1"}, key, algorithm="RS256")
