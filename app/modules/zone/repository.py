from sqlalchemy import select
from sqlalchemy.orm import Session

from app.shared.base_repository import BaseRepository
from app.modules.zone.models import Zone


class ZoneRepository(BaseRepository[Zone]):
    
    search_fields = (
        "nom",
        "ville",
        "code_postal"
    )

    filter_fields = (
        "ville",
        "active"
    )

    sortable_fields = (
        "id",
        "nom",
        "ville",
        "created_at"
    )

    def __init__(self, db: Session):
        super().__init__(db, Zone)

    def get_active_zones(self) -> list[Zone]:

        statement = (
            select(Zone)
            .where(Zone.active.is_(True))
            .order_by(Zone.nom)
        )

        return list(self.db.scalars(statement).all())

    def get_by_ville(self, ville: str) -> list[Zone]:

        statement = (
            select(Zone)
            .where(Zone.ville == ville)
            .order_by(Zone.nom)
        )

        return list(self.db.scalars(statement).all())