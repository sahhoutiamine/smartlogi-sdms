from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from typing import BinaryIO
from app.modules.colis.proof_storage import save_proof 

from sqlalchemy.orm import Session

from app.shared.base_service import BaseService

from app.core.exceptions import (
    NotFoundException,
    BusinessRuleException
)

from app.modules.colis import mapper
from app.modules.colis.repository import ColisRepository

from app.modules.colis.enums import (
    StatutColis,
    ALLOWED_TRANSITIONS,
    TERMINAL_STATUSES
)

from app.modules.colis.schemas import (
    ColisCreate,
    ColisUpdate,
    ColisAssignLivreur,
    ColisStatusUpdate
)

from app.modules.client_expediteur.repository import (
    ClientExpediteurRepository
)

from app.modules.destinataire.repository import (
    DestinataireRepository
)

from app.modules.zone.repository import ZoneRepository
from app.modules.livreur.repository import LivreurRepository

from app.modules.historique_livraison.service import (
    HistoriqueLivraisonService
)

from app.modules.historique_livraison.schemas import (
    HistoriqueLivraisonCreate
)


class ColisService(BaseService):

    PROOF_DIRECTORY = (
        Path(__file__).resolve().parents[3] / "uploads"
    )

    def __init__(self, db: Session):

        super().__init__(
            db,
            ColisRepository(db),
            mapper,
            "Colis"
        )

        self.client_repository = ClientExpediteurRepository(db)

        self.destinataire_repository = DestinataireRepository(db)

        self.zone_repository = ZoneRepository(db)

        self.livreur_repository = LivreurRepository(db)

        self.history_service = HistoriqueLivraisonService(db)

    # -----------------------------------------
    # Validation methods
    # -----------------------------------------

    def get_for_write(self, entity_id: int):

        colis = self.repository.get_for_update(entity_id)

        if colis is None:
            raise NotFoundException("Colis not found")

        return colis

    def validate_references(
        self,
        client_id: int,
        destinataire_id: int,
        zone_id: int
    ):

        if not self.client_repository.exists(client_id):
            raise NotFoundException("ClientExpediteur not found")

        if not self.destinataire_repository.exists(
            destinataire_id
        ):
            raise NotFoundException("Destinataire not found")

        zone = self.zone_repository.get_by_id(zone_id)

        if zone is None:
            raise NotFoundException("Zone not found")

        if not zone.active:
            raise BusinessRuleException("Zone is inactive")

    def validate_not_terminal(self, colis):

        if colis.statut in TERMINAL_STATUSES:
            raise BusinessRuleException(
                "Delivered or cancelled parcels cannot be modified"
            )

    def validate_transition(self, current, target):

        if target not in ALLOWED_TRANSITIONS[current]:

            raise BusinessRuleException(
                f"Invalid transition: {current.value} "
                f"to {target.value}"
            )

    def validate_courier(
        self,
        livreur_id: int,
        zone_id: int,
        require_available: bool = True
    ):

        livreur = self.livreur_repository.get_for_update(
            livreur_id
        )

        if livreur is None:
            raise NotFoundException("Livreur not found")

        if livreur.zone_id != zone_id:
            raise BusinessRuleException(
                "Courier must belong to the parcel zone"
            )

        if require_available and not livreur.disponible:
            raise BusinessRuleException(
                "Courier is unavailable"
            )

        return livreur

    def validate_delivery_proof(self, preuve):

        if not preuve or not preuve.strip():
            raise BusinessRuleException(
                "Proof of delivery is required"
            )

        root = self.PROOF_DIRECTORY.resolve()
        reference = Path(preuve.strip())

        if reference.is_absolute():
            raise BusinessRuleException(
                "Invalid proof of delivery reference"
            )

        proof_path = (root / reference).resolve()

        if (
            not proof_path.is_relative_to(root)
            or not proof_path.is_file()
        ):
            raise BusinessRuleException(
                "Proof of delivery file not found or invalid"
            )

        return proof_path.relative_to(root).as_posix()

    # -----------------------------------------
    # Tracking number
    # -----------------------------------------

    def generate_tracking_number(self) -> str:

        date = datetime.now(timezone.utc).strftime("%Y%m%d")

        while True:

            code = uuid4().hex.upper()

            numero_suivi = f"SL-{date}-{code}"

            if not self.repository.get_by_tracking(numero_suivi):
                return numero_suivi

    # -----------------------------------------
    # Parcel creation
    # -----------------------------------------

    def create(self, data: ColisCreate):

        with self.transaction():

            self.validate_references(
                data.client_expediteur_id,
                data.destinataire_id,
                data.zone_id
            )

            numero_suivi = self.generate_tracking_number()

            colis = mapper.to_model(data, numero_suivi)

            colis = self.repository.create(colis)

            self.history_service.create_history(
                HistoriqueLivraisonCreate(
                    colis_id=colis.id,
                    ancien_statut=None,
                    nouveau_statut=StatutColis.CREE,
                    commentaire="Parcel created"
                )
            )

            response = mapper.to_response(colis)

        return response

    # -----------------------------------------
    # Parcel retrieval
    # -----------------------------------------

    def get_by_tracking(self, numero_suivi: str):

        colis = self.repository.get_by_tracking(
            numero_suivi.strip().upper()
        )

        if colis is None:
            raise NotFoundException("Colis not found")

        return mapper.to_response(colis)

    # -----------------------------------------
    # Parcel update
    # -----------------------------------------

    def update(self, entity_id: int, data: ColisUpdate):

        with self.transaction():

            colis = self.get_for_write(entity_id)

            self.validate_not_terminal(colis)

            changes = data.model_dump(exclude_unset=True)

            client_id = changes.get(
                "client_expediteur_id",
                colis.client_expediteur_id
            )

            destinataire_id = changes.get(
                "destinataire_id",
                colis.destinataire_id
            )

            zone_id = changes.get(
                "zone_id",
                colis.zone_id
            )

            self.validate_references(
                client_id,
                destinataire_id,
                zone_id
            )

            if colis.livreur_id is not None:

                self.validate_courier(
                    colis.livreur_id,
                    zone_id,
                    require_available=False
                )

            colis = mapper.update_model(colis, data)
            colis = self.repository.update(colis)

            response = mapper.to_response(colis)

        return response

    # -----------------------------------------
    # Courier assignment
    # -----------------------------------------

    def assign_livreur(
        self,
        colis_id: int,
        data: ColisAssignLivreur
    ):

        with self.transaction():

            colis = self.get_for_write(colis_id)

            self.validate_not_terminal(colis)

            livreur = self.validate_courier(
                data.livreur_id,
                colis.zone_id
            )

            colis.livreur_id = livreur.id

            colis = self.repository.update(colis)

            response = mapper.to_response(colis)

        return response

    # -----------------------------------------
    # Status management
    # -----------------------------------------

    def update_status(
        self,
        colis_id: int,
        data: ColisStatusUpdate
    ):

        with self.transaction():

            colis = self.get_for_write(colis_id)

            ancien_statut = colis.statut
            nouveau_statut = data.statut

            self.validate_transition(
                ancien_statut,
                nouveau_statut
            )

            if nouveau_statut in {
                StatutColis.EN_LIVRAISON,
                StatutColis.LIVRE
            }:

                if colis.livreur_id is None:
                    raise BusinessRuleException(
                        "A courier must be assigned"
                    )

                self.validate_courier(
                    colis.livreur_id,
                    colis.zone_id,
                    require_available=(
                        nouveau_statut == StatutColis.EN_LIVRAISON
                    )
                )

            if nouveau_statut == StatutColis.COLLECTE:

                colis.date_collecte = datetime.now(timezone.utc)

            if nouveau_statut == StatutColis.LIVRE:

                colis.preuve_livraison = (
                    self.validate_delivery_proof(
                        data.preuve_livraison
                    )
                )

                colis.date_livraison = datetime.now(timezone.utc)

            elif data.preuve_livraison is not None:

                raise BusinessRuleException(
                    "Proof is only accepted when marking "
                    "a parcel as delivered"
                )

            colis.statut = nouveau_statut

            colis = self.repository.update(colis)

            self.history_service.create_history(
                HistoriqueLivraisonCreate(
                    colis_id=colis.id,
                    ancien_statut=ancien_statut,
                    nouveau_statut=nouveau_statut,
                    commentaire=data.commentaire,
                    localisation=data.localisation
                )
            )

            response = mapper.to_response(colis)

        return response

    # -----------------------------------------
    # Delivery history
    # -----------------------------------------

    def get_history(self, colis_id: int):

        return self.history_service.get_by_colis(colis_id)

    # -----------------------------------------
    # Parcel deletion
    # -----------------------------------------

    def delete(self, entity_id: int):

        raise BusinessRuleException(
            "Parcels cannot be deleted. Use cancellation instead"
        )
    
    def upload_proof(self, file: BinaryIO, content_type: str):

        return save_proof(
            file,
            content_type,
            self.PROOF_DIRECTORY
        )