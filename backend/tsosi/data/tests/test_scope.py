import pytest
from rest_framework.test import APIClient

from tsosi.data.enrichment import compute_analytics, update_entity_roles_clc
from tsosi.data.pid_registry.tsosi import REGISTRY_TSOSI
from tsosi.models import Analytic, Entity, Transfer
from tsosi.models.entity import ENTITY_SCOPE_IN, ENTITY_SCOPE_TO_CHECK

from .factories import EntityFactory, IdentifierFactory, TransferFactory


@pytest.fixture
def transfers(db) -> dict[str, Transfer]:
    """
    One transfer to a beneficiary in scope, one to a beneficiary to be
    checked, and one to a beneficiary without scope.
    """
    return {
        scope: TransferFactory.create(
            recipient=EntityFactory.create(scope=scope),
            date_clc={"value": "2024-01-01", "precision": "day"},
        )
        for scope in [ENTITY_SCOPE_IN, ENTITY_SCOPE_TO_CHECK, None]
    }


@pytest.mark.django_db
def test_public_transfers(transfers):
    public = transfers[ENTITY_SCOPE_IN]
    TransferFactory.create(recipient=public.recipient, merged_into=public)
    assert list(Transfer.objects.public()) == [public]

    client = APIClient()
    response = client.get("/api/transfers/")
    assert [t["id"] for t in response.json()["results"]] == [str(public.id)]
    for scope in [ENTITY_SCOPE_TO_CHECK, None]:
        url = f"/api/transfers/{transfers[scope].id}/"
        assert client.get(url).status_code == 404


@pytest.mark.django_db
def test_entity_transfers_pages():
    """The pages hold each transfer of the entity once, the latest first."""
    recipient = EntityFactory.create(scope=ENTITY_SCOPE_IN)
    dates = ["2023-01-01"] * 12 + [None] + ["2024-01-01"] * 12
    transfers = [
        TransferFactory.create(
            recipient=recipient,
            date_clc=date and {"value": date, "precision": "day"},
        )
        for date in dates
    ]
    TransferFactory.create(
        recipient=EntityFactory.create(scope=ENTITY_SCOPE_IN)
    )

    client = APIClient()
    url = f"/api/transfers/?entity_id={recipient.id}"
    results = []
    while url:
        data = client.get(url).json()
        results += data["results"]
        url = data["next"]

    expected = sorted(transfers, key=lambda t: str(t.id))
    expected.sort(
        key=lambda t: t.date_clc["value"] if t.date_clc else "", reverse=True
    )
    assert [t["id"] for t in results] == [str(t.id) for t in expected]


@pytest.mark.django_db
def test_public_entities(transfers):
    update_entity_roles_clc()
    public = transfers[ENTITY_SCOPE_IN]
    assert set(Entity.objects.public()) == {public.emitter, public.recipient}

    client = APIClient()
    for scope in [ENTITY_SCOPE_TO_CHECK, None]:
        transfer = transfers[scope]
        transfer.recipient.refresh_from_db()
        assert not transfer.recipient.is_recipient
        for entity in [transfer.emitter, transfer.recipient]:
            url = f"/api/entities/{entity.id}/"
            assert client.get(url).status_code == 404


@pytest.mark.django_db
def test_entities_pages():
    """The pages hold each entity once, even with the same name."""
    entities = EntityFactory.create_batch(25, is_partner=True)
    Entity.objects.update(name="Same name")

    client = APIClient()
    url = "/api/entities/"
    results = []
    while url:
        data = client.get(url).json()
        results += data["results"]
        url = data["next"]

    assert [e["id"] for e in results] == sorted(str(e.id) for e in entities)


@pytest.mark.django_db
def test_entity_type(transfers):
    """The API shows the TSOSI type of the entities, not their ROR types."""
    update_entity_roles_clc()
    entity = transfers[ENTITY_SCOPE_IN].recipient
    Entity.objects.filter(pk=entity.pk).update(
        tsosi_type="infrastructure", ror_types=["nonprofit"]
    )

    client = APIClient()
    results = client.get("/api/entities/").json()["results"]
    listed = next(e for e in results if e["id"] == str(entity.id))
    detailed = client.get(f"/api/entities/{entity.id}/").json()
    for data in [listed, detailed]:
        assert data["type"] == "infrastructure"
        assert "ror_types" not in data


@pytest.mark.django_db
def test_analytics_of_public_transfers(transfers):
    compute_analytics()
    recipient_ids = set(Analytic.objects.values_list("recipient_id", flat=True))
    assert recipient_ids == {transfers[ENTITY_SCOPE_IN].recipient_id}


@pytest.mark.django_db
def test_merged_entity_redirects_to_retained_one(transfers, registries):
    """
    The page of a merged entity, missing from the frontend's reference data,
    loads the retained entity's: the API redirects its IDs to it.
    """
    update_entity_roles_clc()
    retained = transfers[ENTITY_SCOPE_IN].recipient
    merged = EntityFactory.create(
        merged_with=retained, merged_criteria="test", is_active=False
    )
    IdentifierFactory.create(
        entity=retained, registry_id=REGISTRY_TSOSI, value="T000002"
    )
    IdentifierFactory.create(
        entity=merged, registry_id=REGISTRY_TSOSI, value="T000001"
    )

    client = APIClient()
    # As the frontend requests it
    for merged_id in ["T000001", str(merged.id)]:
        response = client.get(f"/api/entities/{merged_id}?format=json")
        assert response.status_code == 302
        assert response["Location"] == "/api/entities/T000002?format=json"
    response = client.get("/api/entities/T000001?format=json", follow=True)
    assert response.status_code == 200
    assert response.json()["id"] == str(retained.id)
