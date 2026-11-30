import pytest
from django.db import connection

from tsosi.data.enrichment.database_related import (
    update_entity_from_pid_records,
)
from tsosi.data.pid_registry.tsosi import REGISTRY_TSOSI
from tsosi.models.static_data import REGISTRY_WIKIDATA

from ..factories import EntityFactory, IdentifierFactory


def add_record(entity, registry_id: str, value: str, record: dict):
    identifier = IdentifierFactory.create(
        entity=entity, registry_id=registry_id, value=value
    )
    identifier.get_or_create_version(record)
    return identifier


@pytest.mark.django_db
def test_country_source(registries):
    """
    The country source is the first registry with a country, in the order of
    priority of the country: TSOSI record, ROR, Wikidata, then raw data.
    """
    # The entities' query uses DISTINCT ON
    if connection.vendor != "postgresql":
        pytest.skip("Needs PostgreSQL")
    from_wikidata = EntityFactory.create(raw_country="FR", country="FR")
    add_record(from_wikidata, REGISTRY_WIKIDATA, "Q1", {"country": "DE"})
    from_raw = EntityFactory.create(raw_country="FR", country="FR")
    add_record(from_raw, REGISTRY_WIKIDATA, "Q2", {"name": "No country"})
    manual = EntityFactory.create(raw_country="FR", country="FR")
    add_record(manual, REGISTRY_WIKIDATA, "Q3", {"country": "DE"})
    tsosi_id = add_record(manual, REGISTRY_TSOSI, "tsosi1", {"country": "IT"})

    update_entity_from_pid_records()

    for entity in [from_wikidata, from_raw, manual]:
        entity.refresh_from_db()
    assert (from_wikidata.country, from_wikidata.country_source) == (
        "DE",
        "wikidata",
    )
    assert (from_raw.country, from_raw.country_source) == ("FR", "raw")
    assert (manual.country, manual.country_source) == ("IT", "tsosi")

    # Clearing the manual value falls back on the next source
    tsosi_id.get_or_create_version({})
    update_entity_from_pid_records()
    manual.refresh_from_db()
    assert (manual.country, manual.country_source) == ("DE", "wikidata")
