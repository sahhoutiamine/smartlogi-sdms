from sqlalchemy import select
from sqlalchemy.orm import Session

from app.shared.base_repository import BaseRepository
from app.modules.livreur.models import Livreur


class LivreurRepository(BaseRepository[Livreur]):
    
    
    search_fields = (
        "nom",
        "prenom",
        "email",
        "telephone"
    )

    filter_fields = (
        "zone_id",
        "disponible"
    )

    sortable_fields = (
        "id",
        "nom",
        "prenom",
        "created_at"
    )

    def __init__(self, db: Session):
        super().__init__(db, Livreur)

    def get_by_email(self, email: str) -> Livreur | None:

        statement = select(Livreur).where(
            Livreur.email == email
        )

        return self.db.scalars(statement).one_or_none()

    def get_by_zone(self, zone_id: int) -> list[Livreur]:

        statement = (
            select(Livreur)
            .where(Livreur.zone_id == zone_id)
            .order_by(Livreur.id)
        )

        return list(self.db.scalars(statement).all())

    def get_available_by_zone(
        self,
        zone_id: int
    ) -> list[Livreur]:

        statement = (
            select(Livreur)
            .where(
                Livreur.zone_id == zone_id,
                Livreur.disponible.is_(True)
            )
            .order_by(Livreur.id)
        )

        return list(self.db.scalars(statement).all())
    
    def get_for_update(self, livreur_id: int) -> Livreur | None:

        stmt = (
            select(Livreur)
            .where(Livreur.id == livreur_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        return self.db.scalars(stmt).one_or_none()