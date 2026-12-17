from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException

from app.modules.historique_livraison import mapper

from app.modules.historique_livraison.schemas import (
    HistoriqueLivraisonCreate
)

from app.modules.historique_livraison.repository import (
    HistoriqueLivraisonRepository
)

from app.modules.colis.repository import ColisRepository


class HistoriqueLivraisonService:

    def __init__(self, db: Session):

        self.repository = HistoriqueLivraisonRepository(db)
        self.colis_repository = ColisRepository(db)

    def create_history(self, data: HistoriqueLivraisonCreate):

        historique = mapper.to_model(data)

        historique = self.repository.create(historique)

        return mapper.to_response(historique)

    def get_by_colis(self, colis_id: int):

        if not self.colis_repository.exists(colis_id):
            raise NotFoundException("Colis not found")

        historiques = self.repository.get_by_colis(colis_id)

        return [
            mapper.to_response(historique)
            for historique in historiques
        ]

    def get_latest(self, colis_id: int):

        historique = self.repository.get_latest(colis_id)

        if historique is None:
            raise NotFoundException("Delivery history not found")

        return mapper.to_response(historique)