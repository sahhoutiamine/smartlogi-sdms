from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.core.database import get_db
from app.core.config import settings


API = settings.API_V1_PREFIX


# =========================================
# Test client fixture
# =========================================

@pytest.fixture
def client(db):

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)


# =========================================
# Helper function
# =========================================

def create_entity(client, endpoint, data):

    response = client.post(
        f"{API}/{endpoint}",
        json=data
    )

    assert response.status_code == 201, response.text

    return response.json()


# =========================================
# Test data
# =========================================

@pytest.fixture
def parcels(client):

    marker = uuid4().hex[:12]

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
        {
            "nom": "Alami",
            "prenom": "Mohamed",
            "email": f"{uuid4().hex}@example.com",
            "telephone": "0612345678",
            "adresse": "Hay Salam, Safi",
            "ville": "Safi"
        }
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

    items = []

    for index in range(7):

        parcel = create_entity(
            client,
            "colis",
            {
                "description": f"Laptop {marker} {index}",
                "poids": "2.50",
                "prix_livraison": 20 + index * 5,
                "client_expediteur_id": sender["id"],
                "destinataire_id": recipient["id"],
                "zone_id": zone["id"]
            }
        )

        items.append(parcel)

    return {
        "items": items,
        "marker": marker,
        "zone_id": zone["id"]
    }


# =========================================
# Pagination tests
# =========================================

def test_pagination_first_page(client, parcels):

    response = client.get(
        f"{API}/colis",
        params={
            "search": parcels["marker"],
            "page": 1,
            "page_size": 3
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 3
    assert data["total"] == 7
    assert data["page"] == 1
    assert data["total_pages"] == 3
    assert data["has_next"] is True
    assert data["has_previous"] is False


def test_pagination_last_page(client, parcels):

    response = client.get(
        f"{API}/colis",
        params={
            "search": parcels["marker"],
            "page": 3,
            "page_size": 3
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["total"] == 7
    assert data["has_next"] is False
    assert data["has_previous"] is True


def test_search_case_insensitive(client, parcels):

    response = client.get(
        f"{API}/colis",
        params={
            "search": f"LAPTOP {parcels['marker']}"
        }
    )

    assert response.status_code == 200

    assert response.json()["total"] == 7


def test_filter_by_zone(client, parcels):

    response = client.get(
        f"{API}/colis",
        params={
            "zone_id": parcels["zone_id"]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 7

    assert all(
        item["zone_id"] == parcels["zone_id"]
        for item in data["items"]
    )


def test_combined_filters(client, parcels):

    parcel = parcels["items"][0]

    response = client.patch(
        f"{API}/colis/{parcel['id']}/status",
        json={"statut": "COLLECTE"}
    )

    assert response.status_code == 200

    response = client.get(
        f"{API}/colis",
        params={
            "search": parcels["marker"],
            "zone_id": parcels["zone_id"],
            "statut": "COLLECTE"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["id"] == parcel["id"]


def test_sort_by_price(client, parcels):

    response = client.get(
        f"{API}/colis",
        params={
            "search": parcels["marker"],
            "sort_by": "prix_livraison",
            "sort_order": "asc"
        }
    )

    assert response.status_code == 200

    prices = [
        float(item["prix_livraison"])
        for item in response.json()["items"]
    ]

    assert len(prices) == 7

    assert prices == sorted(prices)


def test_empty_search(client):

    response = client.get(
        f"{API}/colis",
        params={
            "search": uuid4().hex
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0
    assert data["total_pages"] == 0
    assert data["has_next"] is False


@pytest.mark.parametrize(
    "params",
    [
        {"page": 0},
        {"sort_by": "invalid_column"},
        {
            "date_debut": "2026-12-20",
            "date_fin": "2026-12-01"
        }
    ]
)
def test_invalid_query_parameters(client, params):

    response = client.get(
        f"{API}/colis",
        params=params
    )

    assert response.status_code == 422