from sqlalchemy import select
from sqlalchemy.orm import Session

from app.shared.base_repository import BaseRepository
from app.modules.destinataire.models import Destinataire


class DestinataireRepository(BaseRepository[Destinataire]):
    
    search_fields = (
        "nom",
        "prenom",
        "email",
        "telephone",
        "ville"
    )

    filter_fields = (
        "ville",
    )

    sortable_fields = (
        "id",
        "nom",
        "prenom",
        "ville",
        "created_at"
    )

    def __init__(self, db: Session):
        super().__init__(db, Destinataire)

    def get_by_phone(self, telephone: str) -> list[Destinataire]:

        statement = (
            select(Destinataire)
            .where(Destinataire.telephone == telephone)
            .order_by(Destinataire.id)
        )

        return list(self.db.scalars(statement).all())