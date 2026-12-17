from sqlalchemy.orm import Session

from app.shared.base_service import BaseService

from app.core.exceptions import (
    NotFoundException,
    ConflictException,
    BusinessRuleException
)

from app.modules.livreur import mapper
from app.modules.livreur.repository import LivreurRepository
from app.modules.zone.repository import ZoneRepository
from app.modules.colis.repository import ColisRepository


class LivreurService(BaseService):

    def __init__(self, db: Session):

        super().__init__(
            db,
            LivreurRepository(db),
            mapper,
            "Livreur"
        )

        self.zone_repository = ZoneRepository(db)
        self.colis_repository = ColisRepository(db)

    def validate_zone(self, zone_id: int):

        zone = self.zone_repository.get_by_id(zone_id)

        if zone is None:
            raise NotFoundException("Zone not found")

        if not zone.active:
            raise BusinessRuleException("Zone is inactive")

        return zone

    def get_for_write(self, entity_id: int):

        livreur = self.repository.get_for_update(entity_id)

        if livreur is None:
            raise NotFoundException("Livreur not found")

        return livreur

    def validate_create(self, data):

        self.validate_zone(data.zone_id)

        existing = self.repository.get_by_email(data.email)

        if existing:
            raise ConflictException("Email already exists")

    def validate_update(self, entity, data):

        if data.email is not None:

            existing = self.repository.get_by_email(data.email)

            if existing and existing.id != entity.id:
                raise ConflictException("Email already exists")

        if (
            data.zone_id is not None
            and data.zone_id != entity.zone_id
        ):

            self.validate_zone(data.zone_id)

            colis = self.colis_repository.get_by_livreur(
                entity.id
            )

            if any(
                item.zone_id != data.zone_id
                for item in colis
            ):
                raise BusinessRuleException(
                    "Cannot change courier zone while "
                    "incompatible parcels are assigned"
                )

    def get_by_zone(self, zone_id: int):

        if not self.zone_repository.exists(zone_id):
            raise NotFoundException("Zone not found")

        livreurs = self.repository.get_by_zone(zone_id)

        return [
            mapper.to_response(livreur)
            for livreur in livreurs
        ]

    def get_available_by_zone(self, zone_id: int):

        self.validate_zone(zone_id)

        livreurs = self.repository.get_available_by_zone(
            zone_id
        )

        return [
            mapper.to_response(livreur)
            for livreur in livreurs
        ]