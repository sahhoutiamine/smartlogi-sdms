from sqlalchemy import select
from sqlalchemy.orm import Session

from app.shared.base_repository import BaseRepository
from app.modules.colis.models import Colis
from app.modules.colis.enums import StatutColis
from datetime import datetime, time, timedelta, timezone

class ColisRepository(BaseRepository[Colis]):
    
    search_fields = (
        "numero_suivi",
        "description"
    )

    filter_fields = (
        "statut",
        "zone_id",
        "livreur_id",
        "client_expediteur_id",
        "destinataire_id"
    )

    sortable_fields = (
        "id",
        "numero_suivi",
        "date_creation",
        "date_livraison",
        "poids",
        "prix_livraison"
    )

    def __init__(self, db: Session):
        super().__init__(db, Colis)

    def get_by_tracking(
        self,
        numero_suivi: str
    ) -> Colis | None:

        statement = select(Colis).where(
            Colis.numero_suivi == numero_suivi
        )

        return self.db.scalars(statement).one_or_none()

    def get_by_status(
        self,
        statut: StatutColis
    ) -> list[Colis]:

        statement = (
            select(Colis)
            .where(Colis.statut == statut)
            .order_by(Colis.id)
        )

        return list(self.db.scalars(statement).all())

    def get_by_client(
        self,
        client_id: int
    ) -> list[Colis]:

        statement = (
            select(Colis)
            .where(Colis.client_expediteur_id == client_id)
            .order_by(Colis.id)
        )

        return list(self.db.scalars(statement).all())

    def get_by_destinataire(
        self,
        destinataire_id: int
    ) -> list[Colis]:

        statement = (
            select(Colis)
            .where(Colis.destinataire_id == destinataire_id)
            .order_by(Colis.id)
        )

        return list(self.db.scalars(statement).all())

    def get_by_livreur(
        self,
        livreur_id: int
    ) -> list[Colis]:

        statement = (
            select(Colis)
            .where(Colis.livreur_id == livreur_id)
            .order_by(Colis.id)
        )

        return list(self.db.scalars(statement).all())

    def get_by_zone(
        self,
        zone_id: int
    ) -> list[Colis]:

        statement = (
            select(Colis)
            .where(Colis.zone_id == zone_id)
            .order_by(Colis.id)
        )

        return list(self.db.scalars(statement).all())

    def get_by_id_for_update(
        self,
        colis_id: int
    ) -> Colis | None:

        statement = (
            select(Colis)
            .where(Colis.id == colis_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        return self.db.scalars(statement).one_or_none()
    
    def get_for_update(self, colis_id: int) -> Colis | None:

        stmt = (
            select(Colis)
            .where(Colis.id == colis_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        return self.db.scalars(stmt).one_or_none()
    
    
    def apply_filters(self, stmt, params):

        stmt = super().apply_filters(stmt, params)

        if params.date_debut is not None:

            start_date = datetime.combine(
                params.date_debut,
                time.min,
                tzinfo=timezone.utc
            )

            stmt = stmt.where(
                Colis.date_creation >= start_date
            )

        if params.date_fin is not None:

            end_date = datetime.combine(
                params.date_fin,
                time.min,
                tzinfo=timezone.utc
            ) + timedelta(days=1)

            stmt = stmt.where(
                Colis.date_creation < end_date
            )

        return stmt