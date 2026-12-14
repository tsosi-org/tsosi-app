from collections import Counter

import requests
from django.core.management.base import BaseCommand, CommandError, CommandParser
from simple_history.utils import bulk_update_with_history

from tsosi.app_settings import app_settings
from tsosi.data.pid_registry.tsosi import REGISTRY_TSOSI
from tsosi.models import Entity

GRIST_RECORDS_URL = (
    "https://tsosi.getgrist.com/api/docs/2iPJerLbR12uiSP7JNZW84"
    "/tables/Entities/records"
)
REQUEST_TIMEOUT = 60

TSOSI_TYPES = [
    "infrastructure",
    "lib_consort",
    "funder",
    "company",
    "rpo",
    "other",
]


class Command(BaseCommand):
    help = (
        "Fill tsosi types from the Grist review table "
        "(see https://github.com/tsosi-org/type-entities)."
    )

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="List the changes without saving them.",
        )

    def handle(self, *args, **options):
        changes = fill_types(fetch_types(), dry_run=options["dry_run"])
        for entity, old_type in changes:
            self.stdout.write(
                f"{entity.name}: {old_type} -> {entity.tsosi_type}"
            )
        counts = Counter(entity.tsosi_type for entity, _ in changes)
        for tsosi_type, count in counts.most_common():
            self.stdout.write(f"{count} to '{tsosi_type}'")
        if options["dry_run"]:
            message = f"Dry run: {len(changes)} entities would be updated."
        else:
            message = f"{len(changes)} entities updated."
        self.stdout.write(self.style.SUCCESS(message))


def fetch_types() -> dict[str, str]:
    """
    Types of the Grist table by TSOSI id. Its `type` column holds the human
    decision, else the automatic proposal.
    """
    api_key = app_settings.GRIST_API_KEY
    if not api_key:
        raise CommandError("The setting TSOSI_GRIST_API_KEY is missing.")
    try:
        resp = requests.get(
            GRIST_RECORDS_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        rows = [record["fields"] for record in resp.json()["records"]]
        types = {row["tsosi_id"]: row["type"] for row in rows if row["type"]}
    except (requests.RequestException, KeyError) as e:
        raise CommandError(f"Could not read the types from Grist: {e!r}")

    if not types:
        raise CommandError("No type found in Grist.")
    unknown = sorted({str(t) for t in types.values()} - set(TSOSI_TYPES))
    if unknown:
        raise CommandError(
            f"Unknown types in Grist {unknown}, expected {TSOSI_TYPES}"
        )
    return types


def fill_types(
    types: dict[str, str], dry_run: bool = False
) -> list[tuple[Entity, str | None]]:
    """
    Update the entities whose type differs from `types` (by TSOSI id).
    An entity without type in Grist keeps its current one, or becomes "other"
    if it has none.
    Returns the changed entities with their previous type.
    """
    new_types = {
        entity.pk: "other"
        for entity in Entity.objects.filter(tsosi_type__isnull=True)
    }
    identifiers = Entity.objects.filter(
        identifiers__registry_id=REGISTRY_TSOSI
    ).values_list("pk", "identifiers__value")
    for pk, tsosi_id in identifiers:
        if tsosi_id in types:
            new_types[pk] = types[tsosi_id]

    changes = []
    for entity in Entity.objects.filter(pk__in=new_types).order_by("name"):
        old_type, new_type = entity.tsosi_type, new_types[entity.pk]
        if old_type != new_type:
            entity.tsosi_type = new_type
            changes.append((entity, old_type))

    if changes and not dry_run:
        # All or nothing, and recorded in the history of the entities
        bulk_update_with_history(
            [entity for entity, _ in changes],
            Entity,
            ["tsosi_type"],
            batch_size=500,
            default_change_reason="fill_tsosi_types",
        )
    return changes
