from app.modules.historique_livraison.models import (
    HistoriqueLivraison
)

from app.modules.historique_livraison.schemas import (
    HistoriqueLivraisonCreate,
    HistoriqueLivraisonResponse
)


def to_model(
    data: HistoriqueLivraisonCreate
) -> HistoriqueLivraison:

    return HistoriqueLivraison(**data.model_dump())


def to_response(
    model: HistoriqueLivraison
) -> HistoriqueLivraisonResponse:

    return HistoriqueLivraisonResponse.model_validate(model)