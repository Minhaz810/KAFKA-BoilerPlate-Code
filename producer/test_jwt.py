import requests
import base64
import json
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicNumbers
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from jose import jwt

token = "eyJhbGciOiJSUzI1NiIsImtpZCI6Im15LWtleS0xIiwidHlwIjoiSldUIn0.eyJzdWIiOiJnYnYxXzFfZDNjY2MzMzdhZjI4NzdjMDhmOGM5Y2I4YjJhNmQ5OTNfNDI5MGVmNzVkNjMwIiwiaWF0IjoxNzczNjUwNDc5LCJleHAiOjE3NzM2NTQwNzksInNjb3BlIjoia2Fma2EifQ.fQ3p_OxpLKeORbXw3TjUv_mFk_XqluoClRDKBhCtsNhrj_Sgv4mlXMJlhjIVHnz-4KQ9dzB8dpLnNHrMu_BdxsPRnhPsRB6wdnIZNXoO2iEVKSB2v0xDz5gPYX5OTqS2H7YeQgI3MRDOHGEqP1Q4P7vnZnbXsJHWekUgMSnMKzPuWLo_o87S38UFbgZ4plGgCF2iN6A-r4hphIv9zMaJDkze0G3kHHhjcCcoI00brTEValWWi_Oiw5qbcsub5QK7u4pDaJXHtz7Gtz_eCyYaXRHtAVF4JU5hbw5ZfFz2F-rH4Bko8MqVKGT3JaWjpPdbMmOFDfY4sFRWO2XJSu1FTQ"

jwks = requests.get("http://localhost:8000/api/v1/kafka-validation/jwks").json()
key = jwks["keys"][0]

def b64url_decode(s):
    s += "=" * (4 - len(s) % 4)
    return int.from_bytes(base64.urlsafe_b64decode(s), "big")

n = b64url_decode(key["n"])
e = b64url_decode(key["e"])
public_key = RSAPublicNumbers(e, n).public_key(default_backend())
public_pem = public_key.public_bytes(
    serialization.Encoding.PEM,
    serialization.PublicFormat.SubjectPublicKeyInfo
).decode()

try:
    decoded = jwt.decode(token, public_pem, algorithms=["RS256"], options={"verify_exp": False})
    print("✅ Valid!", decoded)
except Exception as ex:
    print("❌ Invalid!", ex)