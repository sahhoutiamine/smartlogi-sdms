from sqlalchemy.orm import Session

from app.shared.base_service import BaseService

from app.modules.destinataire import mapper
from app.modules.destinataire.repository import (
    DestinataireRepository
)


class DestinataireService(BaseService):

    def __init__(self, db: Session):

        super().__init__(
            db,
            DestinataireRepository(db),
            mapper,
            "Destinataire"
        )