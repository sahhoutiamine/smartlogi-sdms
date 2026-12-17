from uuid import uuid4

import pytest

from app.core.exceptions import (
    NotFoundException,
    ConflictException,
    BusinessRuleException
)

from app.modules.zone.service import ZoneService
from app.modules.zone.schemas import ZoneCreate

from app.modules.client_expediteur.service import (
    ClientExpediteurService
)

from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate
)

from app.modules.destinataire.service import DestinataireService
from app.modules.destinataire.schemas import DestinataireCreate

from app.modules.livreur.service import LivreurService

from app.modules.livreur.schemas import (
    LivreurCreate,
    LivreurUpdate
)

from app.modules.colis.service import ColisService
from app.modules.colis.enums import StatutColis

from app.modules.colis.schemas import (
    ColisCreate,
    ColisUpdate,
    ColisAssignLivreur,
    ColisStatusUpdate
)


# =========================================
# Test data fixture
# =========================================

@pytest.fixture
def setup_data(db):

    zone_service = ZoneService(db)
    client_service = ClientExpediteurService(db)
    destinataire_service = DestinataireService(db)
    livreur_service = LivreurService(db)

    zone = zone_service.create(
        ZoneCreate(
            nom="Safi Centre",
            ville="Safi"
        )
    )

    other_zone = zone_service.create(
        ZoneCreate(
            nom="Rabat Centre",
            ville="Rabat"
        )
    )

    client = client_service.create(
        ClientExpediteurCreate(
            nom="Alami",
            prenom="Mohamed",
            email=f"{uuid4().hex}@example.com",
            telephone="0612345678",
            adresse="Hay Salam, Safi",
            ville="Safi"
        )
    )

    destinataire = destinataire_service.create(
        DestinataireCreate(
            nom="Amrani",
            prenom="Ahmed",
            telephone="0698765432",
            adresse="Centre Ville, Safi",
            ville="Safi"
        )
    )

    livreur = livreur_service.create(
        LivreurCreate(
            nom="Alami",
            prenom="Omar",
            telephone="0612345678",
            email=f"{uuid4().hex}@example.com",
            zone_id=zone.id
        )
    )

    return {
        "zone": zone,
        "other_zone": other_zone,
        "client": client,
        "destinataire": destinataire,
        "livreur": livreur
    }


# =========================================
# Helper functions
# =========================================

def parcel_data(data):

    return ColisCreate(
        description="Laptop",
        poids="2.50",
        prix_livraison="35.00",
        client_expediteur_id=data["client"].id,
        destinataire_id=data["destinataire"].id,
        zone_id=data["zone"].id
    )


def create_colis(db, data):

    return ColisService(db).create(
        parcel_data(data)
    )


def advance_to_transit(service, colis_id):

    for status in [
        StatutColis.COLLECTE,
        StatutColis.STOCKE,
        StatutColis.EN_TRANSIT
    ]:

        service.update_status(
            colis_id,
            ColisStatusUpdate(statut=status)
        )


def advance_to_delivery(db, data):

    service = ColisService(db)

    colis = create_colis(db, data)

    service.assign_livreur(
        colis.id,
        ColisAssignLivreur(
            livreur_id=data["livreur"].id
        )
    )

    advance_to_transit(service, colis.id)

    return service.update_status(
        colis.id,
        ColisStatusUpdate(
            statut=StatutColis.EN_LIVRAISON
        )
    )


# =========================================
# Business rule tests
# =========================================

def test_duplicate_client_email(db, setup_data):

    service = ClientExpediteurService(db)

    data = ClientExpediteurCreate(
        nom="Alami",
        prenom="Ali",
        email=setup_data["client"].email,
        telephone="0612345678",
        adresse="Hay Salam, Safi",
        ville="Safi"
    )

    with pytest.raises(ConflictException):
        service.create(data)


def test_create_colis_with_history(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    history = service.get_history(colis.id)

    assert colis.statut == StatutColis.CREE

    assert colis.numero_suivi.startswith("SL-")

    assert len(history) == 1

    assert history[0].ancien_statut is None

    assert history[0].nouveau_statut == StatutColis.CREE


def test_unique_tracking_number(db, setup_data):

    first = create_colis(db, setup_data)
    second = create_colis(db, setup_data)

    assert first.numero_suivi != second.numero_suivi


def test_invalid_zone(db, setup_data):

    service = ColisService(db)

    data = parcel_data(setup_data)

    data.zone_id = 2147483647

    with pytest.raises(NotFoundException):
        service.create(data)


def test_assign_valid_courier(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    result = service.assign_livreur(
        colis.id,
        ColisAssignLivreur(
            livreur_id=setup_data["livreur"].id
        )
    )

    assert result.livreur_id == setup_data["livreur"].id


def test_assign_wrong_zone_courier(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    livreur = LivreurService(db).create(
        LivreurCreate(
            nom="Amrani",
            prenom="Ali",
            telephone="0612345678",
            email=f"{uuid4().hex}@example.com",
            zone_id=setup_data["other_zone"].id
        )
    )

    with pytest.raises(BusinessRuleException):

        service.assign_livreur(
            colis.id,
            ColisAssignLivreur(livreur_id=livreur.id)
        )


def test_assign_unavailable_courier(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    LivreurService(db).update(
        setup_data["livreur"].id,
        LivreurUpdate(disponible=False)
    )

    with pytest.raises(BusinessRuleException):

        service.assign_livreur(
            colis.id,
            ColisAssignLivreur(
                livreur_id=setup_data["livreur"].id
            )
        )


def test_valid_status_transition(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    result = service.update_status(
        colis.id,
        ColisStatusUpdate(
            statut=StatutColis.COLLECTE
        )
    )

    history = service.get_history(colis.id)

    assert result.statut == StatutColis.COLLECTE
    assert result.date_collecte is not None

    assert len(history) == 2

    assert history[-1].ancien_statut == StatutColis.CREE

    assert history[-1].nouveau_statut == StatutColis.COLLECTE


def test_invalid_status_transition(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    with pytest.raises(BusinessRuleException):

        service.update_status(
            colis.id,
            ColisStatusUpdate(
                statut=StatutColis.LIVRE
            )
        )

    assert service.get_by_id(colis.id).statut == StatutColis.CREE

    assert len(service.get_history(colis.id)) == 1


def test_delivery_without_courier(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    advance_to_transit(service, colis.id)

    with pytest.raises(BusinessRuleException):

        service.update_status(
            colis.id,
            ColisStatusUpdate(
                statut=StatutColis.EN_LIVRAISON
            )
        )


def test_delivery_without_proof(db, setup_data):

    service = ColisService(db)

    colis = advance_to_delivery(db, setup_data)

    with pytest.raises(BusinessRuleException):

        service.update_status(
            colis.id,
            ColisStatusUpdate(
                statut=StatutColis.LIVRE
            )
        )

    assert (
        service.get_by_id(colis.id).statut
        == StatutColis.EN_LIVRAISON
    )


def test_complete_delivery(
    db,
    setup_data,
    tmp_path,
    monkeypatch
):

    service = ColisService(db)

    colis = advance_to_delivery(db, setup_data)

    monkeypatch.setattr(
        ColisService,
        "PROOF_DIRECTORY",
        tmp_path
    )

    # Test fixture, not a real delivery document
    proof = tmp_path / "delivery-proof.txt"

    proof.write_text(
        "Test proof of delivery",
        encoding="utf-8"
    )

    result = service.update_status(
        colis.id,
        ColisStatusUpdate(
            statut=StatutColis.LIVRE,
            preuve_livraison=proof.name,
            commentaire="Parcel delivered",
            localisation="Safi"
        )
    )

    assert result.statut == StatutColis.LIVRE

    assert result.date_livraison is not None

    assert result.preuve_livraison == proof.name

    assert len(service.get_history(colis.id)) == 6


def test_invalid_zone_change(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    service.assign_livreur(
        colis.id,
        ColisAssignLivreur(
            livreur_id=setup_data["livreur"].id
        )
    )

    with pytest.raises(BusinessRuleException):

        service.update(
            colis.id,
            ColisUpdate(
                zone_id=setup_data["other_zone"].id
            )
        )


def test_cancel_parcel(db, setup_data):

    service = ColisService(db)

    colis = create_colis(db, setup_data)

    result = service.update_status(
        colis.id,
        ColisStatusUpdate(
            statut=StatutColis.ANNULE
        )
    )

    assert result.statut == StatutColis.ANNULE

    assert len(service.get_history(colis.id)) == 2


def test_rollback_when_history_fails(
    db,
    setup_data,
    monkeypatch
):

    service = ColisService(db)

    initial_count = service.repository.count()

    def failing_history(data):
        raise RuntimeError("Simulated history failure")

    monkeypatch.setattr(
        service.history_service,
        "create_history",
        failing_history
    )

    with pytest.raises(RuntimeError):

        service.create(
            parcel_data(setup_data)
        )

    assert service.repository.count() == initial_count