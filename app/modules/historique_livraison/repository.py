from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.historique_livraison.models import (
    HistoriqueLivraison
)


class HistoriqueLivraisonRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        entity: HistoriqueLivraison
    ) -> HistoriqueLivraison:

        self.db.add(entity)
        self.db.flush()
        self.db.refresh(entity)

        return entity

    def get_by_id(
        self,
        historique_id: int
    ) -> HistoriqueLivraison | None:

        return self.db.get(
            HistoriqueLivraison,
            historique_id
        )

    def get_by_colis(
        self,
        colis_id: int
    ) -> list[HistoriqueLivraison]:

        statement = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.colis_id == colis_id)
            .order_by(
                HistoriqueLivraison.date_changement.asc(),
                HistoriqueLivraison.id.asc()
            )
        )

        return list(self.db.scalars(statement).all())