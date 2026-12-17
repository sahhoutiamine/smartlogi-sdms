from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.core.database import get_db
from app.core.config import settings
from app.modules.colis.service import ColisService


API = settings.API_V1_PREFIX


# =========================================
# API test fixture
# =========================================

@pytest.fixture
def client(db, tmp_path, monkeypatch):

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(
        ColisService,
        "PROOF_DIRECTORY",
        tmp_path
    )

    try:

        with TestClient(app) as test_client:
            yield test_client

    finally:

        app.dependency_overrides.pop(get_db, None)


# =========================================
# Helper functions
# =========================================

def create_entity(client, endpoint, data):

    response = client.post(
        f"{API}/{endpoint}",
        json=data
    )

    assert response.status_code == 201, response.text

    return response.json()


def sender_data():

    return {
        "nom": "Alami",
        "prenom": "Mohamed",
        "email": f"{uuid4().hex}@example.com",
        "telephone": "0612345678",
        "adresse": "Hay Salam, Safi",
        "ville": "Safi"
    }


# =========================================
# Tests
# =========================================

def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["database"] == "connected"


def test_create_zone(client):

    zone = create_entity(
        client,
        "zones",
        {
            "nom": "Safi Centre",
            "ville": "Safi"
        }
    )

    assert zone["id"] > 0
    assert zone["nom"] == "Safi Centre"
    assert zone["active"] is True


def test_invalid_client_data(client):

    data = sender_data()

    data["email"] = "invalid-email"

    response = client.post(
        f"{API}/clients-expediteurs",
        json=data
    )

    assert response.status_code == 422


def test_entity_not_found(client):

    response = client.get(
        f"{API}/zones/2147483647"
    )

    assert response.status_code == 404


def test_duplicate_email(client):

    data = sender_data()

    create_entity(
        client,
        "clients-expediteurs",
        data
    )

    response = client.post(
        f"{API}/clients-expediteurs",
        json=data
    )

    assert response.status_code == 409


def test_client_crud(client):

    sender = create_entity(
        client,
        "clients-expediteurs",
        sender_data()
    )

    url = f"{API}/clients-expediteurs/{sender['id']}"

    response = client.get(url)

    assert response.status_code == 200

    response = client.patch(
        url,
        json={"ville": "Casablanca"}
    )

    assert response.status_code == 200

    assert response.json()["ville"] == "Casablanca"

    response = client.delete(url)

    assert response.status_code == 204

    response = client.get(url)

    assert response.status_code == 404


def test_invalid_proof_upload(client):

    response = client.post(
        f"{API}/colis/proofs",
        files={
            "file": (
                "invalid.pdf",
                b"This is not a PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 415


def test_complete_parcel_lifecycle(client):

    zone = create_entity(
        client,
        "zones",
        {
            "nom": "Safi Centre",
            "ville": "Safi"
        }
    )

    sender = create_entity(
        client,
        "clients-expediteurs",
        sender_data()
    )

    recipient = create_entity(
        client,
        "destinataires",
        {
            "nom": "Amrani",
            "prenom": "Ahmed",
            "telephone": "0698765432",
            "adresse": "Centre Ville, Safi",
            "ville": "Safi"
        }
    )

    courier = create_entity(
        client,
        "livreurs",
        {
            "nom": "Alami",
            "prenom": "Omar",
            "telephone": "0623456789",
            "email": f"{uuid4().hex}@example.com",
            "zone_id": zone["id"]
        }
    )

    parcel = create_entity(
        client,
        "colis",
        {
            "description": "Laptop",
            "poids": "2.50",
            "prix_livraison": "35.00",
            "client_expediteur_id": sender["id"],
            "destinataire_id": recipient["id"],
            "zone_id": zone["id"]
        }
    )

    colis_id = parcel["id"]

    url = f"{API}/colis/{colis_id}"

    assert parcel["statut"] == "CREE"

    # Reject invalid status transition
    response = client.patch(
        f"{url}/status",
        json={"statut": "LIVRE"}
    )

    assert response.status_code == 422

    # Assign courier
    response = client.patch(
        f"{url}/assign",
        json={"livreur_id": courier["id"]}
    )

    assert response.status_code == 200

    # Advance through parcel lifecycle
    for statut in [
        "COLLECTE",
        "STOCKE",
        "EN_TRANSIT",
        "EN_LIVRAISON"
    ]:

        response = client.patch(
            f"{url}/status",
            json={"statut": statut}
        )

        assert response.status_code == 200, response.text

    # Reject delivery without proof
    response = client.patch(
        f"{url}/status",
        json={"statut": "LIVRE"}
    )

    assert response.status_code == 422

    # Upload synthetic PDF-signature test data
    response = client.post(
        f"{API}/colis/proofs",
        files={
            "file": (
                "proof.pdf",
                b"%PDF-1.4\nTest fixture\n%%EOF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 201, response.text

    proof = response.json()["preuve_livraison"]

    # Complete delivery
    response = client.patch(
        f"{url}/status",
        json={
            "statut": "LIVRE",
            "preuve_livraison": proof
        }
    )

    assert response.status_code == 200, response.text

    assert response.json()["statut"] == "LIVRE"

    # Verify complete history
    response = client.get(f"{url}/history")

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 6

    assert history[-1]["nouveau_statut"] == "LIVRE"

    # Verify tracking endpoint
    tracking = parcel["numero_suivi"]

    response = client.get(
        f"{API}/colis/tracking/{tracking}"
    )

    assert response.status_code == 200

    assert response.json()["statut"] == "LIVRE"