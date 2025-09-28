from itsdangerous import URLSafeSerializer, BadSignature

class TokenService:
    def __init__(self, secret: str, salt: str = "download-token"):
        self._signer = URLSafeSerializer(secret, salt=salt)

    def sign(self, payload: dict) -> str:
        return self._signer.dumps(payload)

    def verify(self, token: str) -> dict:
        from itsdangerous import BadSignature as _Bad
        try:
            return self._signer.loads(token)
        except _Bad as e:
            raise ValueError("invalid_or_expired_token") from e
