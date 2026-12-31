import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.security import (
    create_access_token,
    generate_refresh_token,
    hash_refresh_token
)
from ..core.exceptions import InvalidCredentialsError
from ..models.db_refresh_token import RefreshTokenDB
from ..repositories.refresh_token_repository import RefreshTokenRepository
from ..repositories.user_repository import UserRepository


logger = logging.getLogger(__name__)


class TokenService:

    def __init__(self):
        self.repository = RefreshTokenRepository()
        self.user_repository = UserRepository()

    def _create_refresh_token(self, db: Session, user_id: int):
        raw_token = generate_refresh_token()

        token = RefreshTokenDB(
            user_id=user_id,
            token_hash=hash_refresh_token(raw_token),
            expires_at=datetime.now(timezone.utc) + timedelta(
                days=settings.refresh_token_expire_days
            )
        )

        self.repository.create(db, token)

        return raw_token

    def _create_token_pair(self, db: Session, user_id: int):
        return {
            "access_token": create_access_token(user_id),
            "refresh_token": self._create_refresh_token(db, user_id),
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60
        }

    def issue_tokens(self, db: Session, user_id: int):
        try:
            tokens = self._create_token_pair(db, user_id)
            db.commit()
            logger.info("Tokens issued | User ID=%s", user_id)
            return tokens

        except Exception:
            db.rollback()
            raise

    def refresh(self, db: Session, raw_token: str):
        try:
            token = self.repository.get_by_hash(
                db, hash_refresh_token(raw_token)
            )

            now = datetime.now(timezone.utc)

            if (
                token is None
                or token.revoked_at is not None
                or token.expires_at <= now
            ):
                logger.warning("Refresh token rejected | Invalid, expired or revoked")
                raise InvalidCredentialsError(
                    "Invalid or expired refresh token"
                )

            user = self.user_repository.get_by_id(
                db, token.user_id
            )

            if user is None or not user.is_active:
                logger.warning("Refresh rejected | Invalid or inactive account")
                raise InvalidCredentialsError(
                    "Invalid or inactive account"
                )

            token.revoked_at = now

            user_id = user.id
            tokens = self._create_token_pair(db, user_id)

            db.commit()
            logger.info("Refresh token rotated | User ID=%s", user_id)

            return tokens

        except Exception:
            db.rollback()
            raise

    def logout(self, db: Session, raw_token: str):
        try:
            token = self.repository.get_by_hash(
                db, hash_refresh_token(raw_token)
            )

            revoked = token is not None and token.revoked_at is None
            if revoked:
                token.revoked_at = datetime.now(timezone.utc)

            db.commit()
            if revoked:
                logger.info("Refresh token revoked")
            else:
                logger.info("Logout completed | No active refresh token")

        except Exception:
            db.rollback()
            raise