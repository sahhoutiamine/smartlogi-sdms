from uuid import uuid4

import pytest

import app.core.models

from app.core.database import SessionLocal

from app.core.models import (
    ClientExpediteur,
    Destinataire,
    Zone,
    Livreur,
    Colis,
    HistoriqueLivraison
)

from app.modules.client_expediteur.repository import (
    ClientExpediteurRepository
)

from app.modules.destinataire.repository import (
    DestinataireRepository
)

from app.modules.zone.repository import ZoneRepository
from app.modules.livreur.repository import LivreurRepository
from app.modules.colis.repository import ColisRepository

from app.modules.historique_livraison.repository import (
    HistoriqueLivraisonRepository
)

from app.modules.colis.enums import StatutColis


@pytest.fixture
def db():
    session = SessionLocal()

    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def zone(db):

    repository = ZoneRepository(db)

    return repository.create(
        Zone(
            nom=f"Test Zone {uuid4().hex[:8]}",
            ville="Safi",
            code_postal="46000",
            active=True
        )
    )


@pytest.fixture
def client(db):

    repository = ClientExpediteurRepository(db)

    return repository.create(
        ClientExpediteur(
            nom="Alami",
            prenom="Mohamed",
            email=f"{uuid4().hex}@example.com",
            telephone="+212612345678",
            adresse="Hay Salam, Safi",
            ville="Safi"
        )
    )


@pytest.fixture
def destinataire(db):

    repository = DestinataireRepository(db)

    return repository.create(
        Destinataire(
            nom="Amrani",
            prenom="Ahmed",
            telephone="+212698765432",
            adresse="Centre Ville, Safi",
            ville="Safi"
        )
    )


@pytest.fixture
def livreur(db, zone):

    repository = LivreurRepository(db)

    return repository.create(
        Livreur(
            nom="Bennani",
            prenom="Youssef",
            email=f"{uuid4().hex}@example.com",
            telephone="+212611223344",
            zone_id=zone.id,
            disponible=True
        )
    )


@pytest.fixture
def colis(db, client, destinataire, zone):

    repository = ColisRepository(db)

    return repository.create(
        Colis(
            numero_suivi=f"TEST-{uuid4().hex}",
            description="Laptop",
            poids=2.50,
            prix_livraison=35.00,
            statut=StatutColis.CREE,
            client_expediteur_id=client.id,
            destinataire_id=destinataire.id,
            zone_id=zone.id
        )
    )


def test_create_client(db, client):

    assert client.id is not None
    assert client.created_at is not None


def test_get_client_by_id(db, client):

    repository = ClientExpediteurRepository(db)

    result = repository.get_by_id(client.id)

    assert result is not None
    assert result.email == client.email


def test_get_client_by_email(db, client):

    repository = ClientExpediteurRepository(db)

    result = repository.get_by_email(client.email)

    assert result.id == client.id


def test_update_client(db, client):

    repository = ClientExpediteurRepository(db)

    client.ville = "Casablanca"

    result = repository.update(client)

    assert result.ville == "Casablanca"


def test_delete_client(db, client):

    repository = ClientExpediteurRepository(db)

    client_id = client.id

    repository.delete(client)

    assert repository.get_by_id(client_id) is None


def test_get_destinataire_by_phone(db, destinataire):

    repository = DestinataireRepository(db)

    results = repository.get_by_phone(
        destinataire.telephone
    )

    assert destinataire.id in [
        item.id for item in results
    ]


def test_get_active_zones(db, zone):

    repository = ZoneRepository(db)

    results = repository.get_active_zones()

    assert zone.id in [item.id for item in results]


def test_get_available_livreurs(db, zone, livreur):

    repository = LivreurRepository(db)

    results = repository.get_available_by_zone(zone.id)

    assert livreur.id in [item.id for item in results]


def test_create_colis(db, colis):

    assert colis.id is not None
    assert colis.statut == StatutColis.CREE


def test_get_colis_by_tracking(db, colis):

    repository = ColisRepository(db)

    result = repository.get_by_tracking(
        colis.numero_suivi
    )

    assert result.id == colis.id


def test_get_colis_by_status(db, colis):

    repository = ColisRepository(db)

    results = repository.get_by_status(
        StatutColis.CREE
    )

    assert colis.id in [item.id for item in results]


def test_create_historique(db, colis):

    repository = HistoriqueLivraisonRepository(db)

    historique = repository.create(
        HistoriqueLivraison(
            colis_id=colis.id,
            ancien_statut=None,
            nouveau_statut=StatutColis.CREE,
            commentaire="Colis created"
        )
    )

    assert historique.id is not None
    assert historique.colis_id == colis.id


def test_get_historique_by_colis(db, colis):

    repository = HistoriqueLivraisonRepository(db)

    repository.create(
        HistoriqueLivraison(
            colis_id=colis.id,
            ancien_statut=None,
            nouveau_statut=StatutColis.CREE
        )
    )

    repository.create(
        HistoriqueLivraison(
            colis_id=colis.id,
            ancien_statut=StatutColis.CREE,
            nouveau_statut=StatutColis.COLLECTE
        )
    )

    results = repository.get_by_colis(colis.id)

    assert len(results) == 2
    assert results[0].nouveau_statut == StatutColis.CREE
    assert results[1].nouveau_statut == StatutColis.COLLECTE