from sqlalchemy.orm import Session

from app.shared.base_service import BaseService

from app.modules.zone import mapper
from app.modules.zone.repository import ZoneRepository


class ZoneService(BaseService):

    def __init__(self, db: Session):

        super().__init__(
            db,
            ZoneRepository(db),
            mapper,
            "Zone"
        )

    def get_active(self):

        zones = self.repository.get_active()

        return [
            mapper.to_response(zone)
            for zone in zones
        ]

    def get_by_ville(self, ville: str):

        zones = self.repository.get_by_ville(ville)

        return [
            mapper.to_response(zone)
            for zone in zones
        ]