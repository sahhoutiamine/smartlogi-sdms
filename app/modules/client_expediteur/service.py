from sqlalchemy.orm import Session

from app.shared.base_service import BaseService
from app.core.exceptions import ConflictException

from app.modules.client_expediteur import mapper
from app.modules.client_expediteur.repository import (
    ClientExpediteurRepository
)


class ClientExpediteurService(BaseService):

    def __init__(self, db: Session):

        super().__init__(
            db,
            ClientExpediteurRepository(db),
            mapper,
            "ClientExpediteur"
        )

    def validate_create(self, data):

        existing = self.repository.get_by_email(data.email)

        if existing:
            raise ConflictException("Email already exists")

    def validate_update(self, entity, data):

        if data.email is not None:

            existing = self.repository.get_by_email(data.email)

            if existing and existing.id != entity.id:
                raise ConflictException("Email already exists")