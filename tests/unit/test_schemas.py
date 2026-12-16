import pytest

from pydantic import ValidationError

from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate
)

from app.modules.destinataire.schemas import DestinataireUpdate

from app.modules.colis.schemas import (
    ColisCreate,
    ColisStatusUpdate
)

from app.modules.colis.enums import StatutColis


def test_valid_client():

    client = ClientExpediteurCreate(
        nom="Alami",
        prenom="Mohamed",
        email="mohamed@example.com",
        telephone="0612345678",
        adresse="Hay Salam, Safi",
        ville="Safi"
    )

    assert client.telephone == "+212612345678"


def test_invalid_phone():

    with pytest.raises(ValidationError):
        ClientExpediteurUpdate(
            telephone="123456"
        )


def test_invalid_email():

    with pytest.raises(ValidationError):
        ClientExpediteurUpdate(
            email="invalid-email"
        )


def test_partial_update():

    data = ClientExpediteurUpdate(
        ville="Casablanca"
    )

    assert data.model_dump(exclude_unset=True) == {
        "ville": "Casablanca"
    }


def test_required_field_cannot_be_null():

    with pytest.raises(ValidationError):
        ClientExpediteurUpdate(nom=None)


def test_optional_email_can_be_null():

    data = DestinataireUpdate(email=None)

    assert data.model_dump(exclude_unset=True) == {
        "email": None
    }


def test_valid_colis():

    colis = ColisCreate(
        description="Laptop",
        poids="2.50",
        prix_livraison="35.00",
        client_expediteur_id=1,
        destinataire_id=1,
        zone_id=1
    )

    assert colis.poids > 0


def test_invalid_weight():

    with pytest.raises(ValidationError):
        ColisCreate(
            description="Laptop",
            poids=-2,
            prix_livraison=35,
            client_expediteur_id=1,
            destinataire_id=1,
            zone_id=1
        )


def test_invalid_status():

    with pytest.raises(ValidationError):
        ColisStatusUpdate(
            statut="INVALID_STATUS"
        )


def test_valid_status():

    data = ColisStatusUpdate(
        statut="COLLECTE"
    )

    assert data.statut == StatutColis.COLLECTE


def test_forbidden_creation_field():

    with pytest.raises(ValidationError):
        ColisCreate(
            description="Laptop",
            poids=2,
            prix_livraison=35,
            client_expediteur_id=1,
            destinataire_id=1,
            zone_id=1,
            statut="LIVRE"
        )