from sqlalchemy import select
from sqlalchemy.orm import Session

from app.shared.base_repository import BaseRepository
from app.modules.client_expediteur.models import ClientExpediteur


class ClientExpediteurRepository(BaseRepository[ClientExpediteur]):
    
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
        super().__init__(db, ClientExpediteur)

    def get_by_email(self, email: str) -> ClientExpediteur | None:

        statement = select(ClientExpediteur).where(
            ClientExpediteur.email == email
        )

        return self.db.scalars(statement).one_or_none()