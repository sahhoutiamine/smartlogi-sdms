from fastapi import APIRouter

from app.core.dependencies import DBSession

from app.modules.historique_livraison.service import (
    HistoriqueLivraisonService
)

from app.modules.historique_livraison.schemas import (
    HistoriqueLivraisonResponse
)


router = APIRouter(
    prefix="/historique-livraison",
    tags=["Historique livraison"]
)


@router.get(
    "/colis/{colis_id}",
    response_model=list[HistoriqueLivraisonResponse]
)
def get_history(colis_id: int, db: DBSession):

    return HistoriqueLivraisonService(db).get_by_colis(colis_id)


@router.get(
    "/colis/{colis_id}/latest",
    response_model=HistoriqueLivraisonResponse
)
def get_latest_history(colis_id: int, db: DBSession):

    return HistoriqueLivraisonService(db).get_latest(colis_id)