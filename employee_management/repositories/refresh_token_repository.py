from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.db_refresh_token import RefreshTokenDB


class RefreshTokenRepository:

    def create(self, db: Session, token: RefreshTokenDB):
        db.add(token)
        db.flush()
        return token

    def get_by_hash(self, db: Session, token_hash: str):
        statement = (
            select(RefreshTokenDB)
            .where(RefreshTokenDB.token_hash == token_hash)
            .with_for_update() # locks the selected dtabase row until transaction completes
        )

        return db.scalars(statement).first()