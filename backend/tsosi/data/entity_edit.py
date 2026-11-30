"""
Manual edition of an entity's profile by its members or the TSOSI team, and
creation of the entities added in the Data Contribution Hub or by the team.
The changes are recorded with their user by `django-simple-history`, on
`Entity` and `InfrastructureDetails`. New identifiers are recorded by their
`IdentifierEntityMatching`.

Edited values that are computed from PID records (name, country, ...) are
stored in the entity's TSOSI identifier record, which has the highest
priority when computing those fields (see `update_entity_from_pid_records`).
This way, the manual edits are not overwritten by ROR/Wikidata refreshes.
"""

import logging
from datetime import date

import nh3
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction

from tsosi.data.pid_registry.tsosi import REGISTRY_TSOSI, generate_tsosi_id
from tsosi.data.signals import identifiers_created, identifiers_fetched
from tsosi.models import (
    Entity,
    Identifier,
    IdentifierEntityMatching,
    InfrastructureDetails,
)
from tsosi.models.identifier import MATCH_CRITERIA_FROM_INPUT
from tsosi.models.static_data import REGISTRY_ROR, REGISTRY_WIKIDATA
from tsosi.models.utils import MATCH_SOURCE_MANUAL

logger = logging.getLogger(__name__)

# Entity fields editable from the Hub's Public page tab.
ENTITY_FIELDS = [
    "name",
    "short_name",
    "country",
    "date_inception",
    "description",
    "is_barcelona",
    "website",
    "wikipedia_url",
    "open_science_policy_url",
]
INFRASTRUCTURE_FIELDS = [
    "support_url",
    "posi_url",
    "infra_finder_url",
    "date_scoss_start",
    "date_scoss_end",
]
EDITABLE_REGISTRIES = [REGISTRY_ROR, REGISTRY_WIKIDATA]

# Allowed HTML in entity descriptions, which are rendered as raw HTML.
DESCRIPTION_ALLOWED_TAGS = {"a", "b", "strong", "i", "em", "br", "p"}
DESCRIPTION_ALLOWED_ATTRIBUTES = {"a": {"href"}}


def sanitize_description(value: str | None) -> str | None:
    if value is None:
        return None
    value = nh3.clean(
        value,
        tags=DESCRIPTION_ALLOWED_TAGS,
        attributes=DESCRIPTION_ALLOWED_ATTRIBUTES,
        url_schemes={"http", "https", "mailto"},
    ).strip()
    return value or None


def json_value(value):
    """Format a python value for JSON storage."""
    if isinstance(value, date):
        return value.isoformat()
    return value


def update_tsosi_record(entity: Entity, values: dict) -> bool:
    """
    Update the entity's TSOSI identifier record with the given values.
    """
    identifier, created = Identifier.objects.get_or_create(
        registry_id=REGISTRY_TSOSI,
        entity=entity,
        defaults={"value": generate_tsosi_id()},
    )
    if created:
        IdentifierEntityMatching.objects.create(
            entity=entity,
            identifier=identifier,
            match_source=MATCH_SOURCE_MANUAL,
            match_criteria=MATCH_CRITERIA_FROM_INPUT,
            comments="Created from an entity edit.",
        )
    record = {}
    if identifier.current_version is not None:
        record = dict(identifier.current_version.value)
    for field, value in values.items():
        if value is None:
            record.pop(field, None)
        else:
            record[field] = json_value(value)
    _, new_version = identifier.get_or_create_version(record)
    return new_version


def editor_label(user) -> str:
    """
    The editor, as shown in the identifiers' matching comments and the logs.
    The TSOSI team are labeled as such: their account may have no e-mail.
    """
    if user.is_staff:
        return f"TSOSI admin {user.email or user.get_username()}"
    return user.email


def update_identifiers(
    entity: Entity, identifiers: dict[str, str | None], comments: str
) -> tuple[dict, list[str]]:
    """
    Add the given identifiers to the entity, for the registries where it has
    none. `comments` explains their matching.
    """
    changes = {}
    created_registries = []
    for registry_id, new_value in identifiers.items():
        if (
            not new_value
            or entity.identifiers.filter(registry_id=registry_id).exists()
        ):
            continue
        identifier = Identifier.objects.create(
            registry_id=registry_id, value=new_value, entity=entity
        )
        IdentifierEntityMatching.objects.create(
            entity=entity,
            identifier=identifier,
            match_source=MATCH_SOURCE_MANUAL,
            match_criteria=MATCH_CRITERIA_FROM_INPUT,
            comments=comments,
        )
        created_registries.append(registry_id)
        changes[f"identifiers.{registry_id}"] = {"old": None, "new": new_value}
    return changes, created_registries


@transaction.atomic
def apply_entity_edit(
    entity: Entity,
    user,
    data: dict,
    logo: UploadedFile | None = None,
    icon: UploadedFile | None = None,
) -> dict:
    """
    Apply the given validated edit data to the entity.
    Only the keys present in `data` are updated.
    Return the performed changes.

    :param data:    The validated data. It can contain the keys from
                    `ENTITY_FIELDS`, plus:
                    - `identifiers`: {registry_id: value | None}
                    - `infrastructure`: {field: value} with fields from
                      `INFRASTRUCTURE_FIELDS`
    """
    changes = {}

    # Entity fields
    entity_values = {f: data[f] for f in ENTITY_FIELDS if f in data}
    if "description" in entity_values:
        entity_values["description"] = sanitize_description(
            entity_values["description"]
        )
    for field, value in entity_values.items():
        old_value = getattr(entity, field)
        if old_value != value:
            changes[field] = {
                "old": json_value(old_value),
                "new": json_value(value),
            }
            setattr(entity, field, value)
    if "country" in changes:
        entity.country_source = "tsosi" if entity.country else None
    if "wikipedia_url" in changes:
        # The extract of the new page will be fetched by the wiki data update
        entity.wikipedia_extract = None
        entity.date_wikipedia_fetched = None
    record_updated = False
    if changes:
        record_updated = update_tsosi_record(
            entity, {f: entity_values[f] for f in changes}
        )

    # Logo & icon. The previous files are kept in the storage, only
    # unlinked, so that they can be restored from the entity's history.
    old_files = {}
    if logo is not None:
        old_files["logo"] = entity.logo.name or None
        entity.logo = logo
        entity.manual_logo = True
    if icon is not None:
        old_files["icon"] = entity.icon.name or None
        entity.icon = icon

    # Saved only when changed, so as not to add an empty history record
    if changes or old_files:
        entity.save()
    for field, old_name in old_files.items():
        # The new file name is only known once saved
        changes[field] = {"old": old_name, "new": getattr(entity, field).name}

    # Infrastructure details
    infra_values = data.get("infrastructure")
    if infra_values:
        try:
            infra = entity.infrastructure_details
        except InfrastructureDetails.DoesNotExist:
            infra = InfrastructureDetails(entity=entity)
        infra_changed = False
        for field in INFRASTRUCTURE_FIELDS:
            if field not in infra_values:
                continue
            old_value = getattr(infra, field)
            new_value = infra_values[field]
            if old_value != new_value:
                changes[f"infrastructure.{field}"] = {
                    "old": json_value(old_value),
                    "new": json_value(new_value),
                }
                setattr(infra, field, new_value)
                infra_changed = True
        if infra_changed:
            infra.save()

    # Identifiers
    created_registries = []
    if data.get("identifiers"):
        id_changes, created_registries = update_identifiers(
            entity, data["identifiers"], f"Entity edit by {editor_label(user)}."
        )
        changes.update(id_changes)

    if not changes:
        return changes

    logger.info(
        f"Entity {entity.id} edited by {editor_label(user)}: "
        f"{list(changes.keys())}"
    )

    # Trigger the fetching of the new PID records and the re-computation of
    # the entity fields.
    if created_registries:
        identifiers_created.send(None, registries=created_registries)
    if record_updated or any(k.startswith("identifiers.") for k in changes):
        identifiers_fetched.send(None, registry_id=REGISTRY_TSOSI)
    return changes


def create_entity(
    name: str,
    comments: str,
    country: str | None = None,
    website: str | None = None,
    identifier: tuple[str, str] | None = None,
    scope: str | None = None,
) -> Entity:
    """
    Create an entity missing from TSOSI, outside of the ingestion: from the
    values of its ROR or Wikidata record, whose fetching is then triggered,
    or from its name only. It gets a TSOSI ID, like the ingested entities.
    It's not public until a transfer involving it is published.

    :param comments:    How it was added, for its identifiers' matching.
    :param identifier:  The registry and value of its ROR or Wikidata ID.
    """
    if website and len(website) > Entity._meta.get_field("website").max_length:
        website = None
    entity = Entity.objects.create(
        raw_name=name,
        name=name,
        raw_country=country,
        country=country,
        raw_website=website,
        website=website,
        scope=scope,
    )
    identifiers = {REGISTRY_TSOSI: generate_tsosi_id()}
    if identifier is not None:
        identifiers[identifier[0]] = identifier[1]
    _, created_registries = update_identifiers(entity, identifiers, comments)
    registries = [r for r in created_registries if r != REGISTRY_TSOSI]
    if registries:
        identifiers_created.send(None, registries=registries)
    return entity


@transaction.atomic
def create_hub_entity(
    organization: Entity,
    user,
    name: str,
    country: str | None = None,
    website: str | None = None,
    identifier: tuple[str, str] | None = None,
) -> Entity:
    """
    Create an entity missing from TSOSI, added in the Data Contribution Hub
    by the organization, as a beneficiary or intermediary of its supports.
    See `create_entity`.
    """
    entity = create_entity(
        name,
        f"Added in the Hub by {editor_label(user)}.",
        country=country,
        website=website,
        identifier=identifier,
    )
    entity.added_in_hub_by.add(organization)
    logger.info(
        f"Entity {entity.id} added in the Hub by {editor_label(user)}, for "
        f"{organization.id}."
    )
    return entity


@transaction.atomic
def create_team_entity(
    user,
    name: str,
    country: str | None = None,
    website: str | None = None,
    identifier: tuple[str, str] | None = None,
    scope: str | None = None,
) -> Entity:
    """
    Create an entity missing from TSOSI, added by the TSOSI team in the
    Django admin, to fill its profile in its Hub's Public page tab.
    See `create_entity`.
    """
    entity = create_entity(
        name,
        f"Added in the admin by {editor_label(user)}.",
        country=country,
        website=website,
        identifier=identifier,
        scope=scope,
    )
    logger.info(
        f"Entity {entity.id} added in the admin by {editor_label(user)}."
    )
    return entity
