import pytest
import requests
from django.core.management import call_command
from django.core.management.base import CommandError

from tsosi.data.pid_registry.tsosi import REGISTRY_TSOSI

from .factories import EntityFactory, IdentifierFactory

REQUESTS_GET = "tsosi.management.commands.fill_tsosi_types.requests.get"


def entity_with_tsosi_id(value, **kwargs):
    entity = EntityFactory.create(**kwargs)
    IdentifierFactory.create(
        entity=entity, registry_id=REGISTRY_TSOSI, value=value
    )
    return entity


@pytest.fixture
def grist(mocker, settings):
    """Set the types returned by Grist, by TSOSI id."""
    settings.TSOSI_GRIST_API_KEY = "key"
    get = mocker.patch(REQUESTS_GET)

    def set_types(types):
        get.return_value.json.return_value = {
            "records": [
                {"id": i, "fields": {"tsosi_id": tsosi_id, "type": tsosi_type}}
                for i, (tsosi_id, tsosi_type) in enumerate(types.items())
            ]
        }
        return get

    return set_types


@pytest.mark.django_db
def test_fill_types(registries, grist):
    rpo = entity_with_tsosi_id("T000001")
    consortium = entity_with_tsosi_id("T000002", tsosi_type="other")
    to_review = entity_with_tsosi_id("T000003", tsosi_type="funder")
    absent = entity_with_tsosi_id("T000004", tsosi_type="company")
    untyped = entity_with_tsosi_id("T000005")
    grist(
        {
            "T000001": "rpo",
            "T000002": "lib_consort",
            "T000003": "",
            "T999999": "company",
        }
    )

    call_command("fill_tsosi_types")

    for entity in (rpo, consortium, to_review, absent, untyped):
        entity.refresh_from_db()
    assert rpo.tsosi_type == "rpo"
    assert consortium.tsosi_type == "lib_consort"
    # No type in Grist: an existing type is kept, a missing one becomes other
    assert to_review.tsosi_type == "funder"
    assert absent.tsosi_type == "company"
    assert untyped.tsosi_type == "other"
    # Only the changes are recorded in the history
    latest = consortium.history.latest()
    assert latest.tsosi_type == "lib_consort"
    assert latest.history_change_reason == "fill_tsosi_types"
    assert not to_review.history.filter(
        history_change_reason="fill_tsosi_types"
    ).exists()


@pytest.mark.django_db
def test_dry_run(registries, grist, capsys):
    entity = entity_with_tsosi_id("T000001", name="CNRS", tsosi_type="funder")
    grist({"T000001": "rpo"})

    call_command("fill_tsosi_types", "--dry-run")

    entity.refresh_from_db()
    assert entity.tsosi_type == "funder"
    assert "CNRS: funder -> rpo" in capsys.readouterr().out


@pytest.mark.django_db
@pytest.mark.parametrize(
    "types",
    [
        {},
        {"T000001": ""},
        {"T000001": "rpo", "T000002": "library consortia"},
    ],
)
def test_nothing_saved_on_wrong_types(registries, grist, types):
    entity = entity_with_tsosi_id("T000001", tsosi_type="funder")
    grist(types)

    with pytest.raises(CommandError):
        call_command("fill_tsosi_types")

    entity.refresh_from_db()
    assert entity.tsosi_type == "funder"


@pytest.mark.django_db
def test_grist_unreachable(registries, grist):
    untyped = entity_with_tsosi_id("T000001")
    grist({}).side_effect = requests.ConnectionError

    with pytest.raises(CommandError):
        call_command("fill_tsosi_types")

    untyped.refresh_from_db()
    assert untyped.tsosi_type is None


def test_missing_api_key(settings):
    settings.TSOSI_GRIST_API_KEY = None
    with pytest.raises(CommandError, match="TSOSI_GRIST_API_KEY"):
        call_command("fill_tsosi_types")
