from datetime import datetime

from pydantic import Field

from app.modules.colis.enums import StatutColis

from app.shared.validators import (
    AppSchema,
    ResponseSchema,
    UpdateSchema,
    PositiveId,
    Weight,
    Price,
    Description
)


class ColisBase(AppSchema):
    description: Description
    poids: Weight
    prix_livraison: Price

    client_expediteur_id: PositiveId
    destinataire_id: PositiveId
    zone_id: PositiveId


class ColisCreate(ColisBase):
    pass


class ColisUpdate(UpdateSchema):
    description: Description | None = None
    poids: Weight | None = None
    prix_livraison: Price | None = None
    client_expediteur_id: PositiveId | None = None
    destinataire_id: PositiveId | None = None
    zone_id: PositiveId | None = None


class ColisAssignLivreur(AppSchema):
    livreur_id: PositiveId


class ColisStatusUpdate(AppSchema):
    statut: StatutColis

    commentaire: str | None = Field(
        default=None,
        max_length=1000
    )

    localisation: str | None = Field(
        default=None,
        max_length=255
    )

    preuve_livraison: str | None = Field(
        default=None,
        max_length=500
    )


class ColisResponse(ColisBase, ResponseSchema):
    id: int
    numero_suivi: str
    statut: StatutColis

    livreur_id: int | None
    preuve_livraison: str | None

    date_creation: datetime
    date_collecte: datetime | None
    date_livraison: datetime | None
    updated_at: datetime