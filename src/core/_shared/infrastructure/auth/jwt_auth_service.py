import os
import jwt
import dotenv

from src.core._shared.infrastructure.auth.auth_interface import AuthServiceInterface


dotenv.load_dotenv()


class JWTAuthService(AuthServiceInterface):
    def __init__(self, token: str = "") -> None:
        raw_public_key = os.getenv("AUTH_PUBLIC_KEY")
        self.public_key = f"-----BEGIN PUBLIC KEY-----\n{raw_public_key}\n-----END PUBLIC KEY-----\n"
        self.token = token.replace("Bearer ", "", 1)

    def _decode_token(self) -> dict:
        try:
            return jwt.decode(
                self.token,
                self.public_key,
                algorithms=["RS256"],
                audience="account"
            )
        except jwt.PyJWTError:
            # TODO: logger.error("...")
            return {}

    def is_authenticated(self) -> bool:
        return bool(self._decode_token())

    def has_role(self, role: str) -> bool:
        return role in self._decode_token().get("realm_access", {}).get("roles", [])
    