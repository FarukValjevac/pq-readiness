import jwt

token = jwt.encode({"sub": "1"}, key, algorithm="RS256")
