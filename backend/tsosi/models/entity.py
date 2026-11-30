from __future__ import annotations

import re
import uuid

from django.core.validators import MaxLengthValidator, MinLengthValidator
from django.db import models
from django.db.models import Q
from simple_history.models import HistoricalRecords

from .api_request import ApiRequest
from .registry import Registry
from .utils import TimestampedModel


def entity_logo_path(instance: Entity, filename: str) -> str:
    """Return the file path where to store the entity logo file"""
    return f"{instance.id}/logo/{filename}"


def entity_icon_path(instance: Entity, filename: str) -> str:
    """Return the file path where to store the entity icon file"""
    return f"{instance.id}/icon/{filename}"


ENTITY_SCOPE_IN = "in_scope"
ENTITY_SCOPE_OUT = "out_of_scope"
ENTITY_SCOPE_TO_CHECK = "to_check"
ENTITY_SCOPE_CHOICES = {
    ENTITY_SCOPE_IN: "In TSOSI's scope",
    ENTITY_SCOPE_OUT: "Not in TSOSI's scope",
    ENTITY_SCOPE_TO_CHECK: "To be checked by the TSOSI team",
}


class EntityQuerySet(models.QuerySet):
    def get_by_any_id(objects, id_value: str) -> Entity:
        from tsosi.models.static_data import PID_REGEX_OPTIONS
        from tsosi.models.utils import UUID4_REGEX

        registry_id = None
        if re.match(UUID4_REGEX, id_value):
            entity = objects.get(id=id_value)
        else:
            for r_id, r_pattern in PID_REGEX_OPTIONS:
                if re.match(r_pattern, id_value):
                    registry_id = r_id
                    break
            entity = objects.filter(
                identifiers__registry_id=registry_id,
                identifiers__value=id_value,
            )
            if not entity.exists():
                raise Entity.DoesNotExist()
            entity = entity.last()
        return entity

    def public(objects):
        """
        Return the entities shown on the public site: the active entities
        involved in 1+ public transfer, and the partners.
        """
        return objects.filter(is_active=True).filter(
            Q(is_emitter=True)
            | Q(is_recipient=True)
            | Q(is_agent=True)
            | Q(is_partner=True)
        )


class Entity(TimestampedModel):
    """
    Represents an entity involved in a transfer.
    """

    objects = EntityQuerySet.as_manager()
    history = HistoricalRecords()
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    # The following attributes prefixed with `raw_` corresponds to default
    # values to be used for the CLC values without the prefixes.
    # We might consider renaming them with the prefix `default_` ..
    raw_name = models.CharField(max_length=512)
    raw_country = models.CharField(
        max_length=2,
        null=True,
        validators=[MinLengthValidator(2), MaxLengthValidator(2)],
    )
    raw_website = models.URLField(max_length=256, null=True)

    # Description text taking is prioritized over the Wikipedia extract.
    # It corresponds to a manual input, only for the infrastructures for now.
    description = models.TextField(null=True)
    # If Ture, this prevents modifications of the `logo_url` field
    manual_logo = models.BooleanField(default=False)

    # Short name for an entity.
    short_name = models.CharField(max_length=128, null=True)
    icon = models.ImageField(
        upload_to=entity_icon_path, max_length=256, null=True
    )

    ## CLC fields filled from raw data and PID records.
    name = models.CharField(max_length=512)
    country = models.CharField(
        max_length=2,
        null=True,
        validators=[MinLengthValidator(2), MaxLengthValidator(2)],
    )
    country_source = models.CharField(max_length=16, null=True)
    website = models.URLField(max_length=256, null=True)
    date_inception = models.DateField(null=True)
    ror_types = models.JSONField(null=True)
    tsosi_type = models.CharField(null=True, max_length=512)

    logo_url = models.CharField(max_length=256, null=True)
    logo = models.ImageField(
        upload_to=entity_logo_path, max_length=256, null=True
    )
    date_logo_fetched = models.DateTimeField(null=True)

    wikipedia_url = models.CharField(max_length=512, null=True)
    wikipedia_extract = models.TextField(null=True)
    date_wikipedia_fetched = models.DateTimeField(null=True)

    # The institution's open science policy page. A manual input, from the
    # entity's profile edit.
    open_science_policy_url = models.URLField(max_length=512, null=True)

    is_partner = models.BooleanField(default=False)
    # Whether the entity, as a beneficiary, is in TSOSI's scope. Only the
    # transfers to a beneficiary in scope are public. Null for the entities
    # that are not beneficiaries.
    scope = models.CharField(
        max_length=16, choices=ENTITY_SCOPE_CHOICES, null=True
    )
    is_barcelona = models.BooleanField(default=False)
    # Whether transfer amounts should be hidden for this partner, overridable
    # per-transfer visibility (see `Transfer.hide_amount`)
    hide_amount = models.BooleanField(default=False)
    # Coordinates according to WGS84 coordinates system in form `POINT(LNG LAT)`
    # TODO: Use two distinct fields, `lon` & `lat` for coordinates as we will
    # never use something else than point coordinates.
    coordinates = models.TextField(null=True)

    ##  Clc booleans indicating if the entity is involved in 1+ transfer
    #   as an emitter, recipient, agent
    is_emitter = models.BooleanField(default=False)
    is_recipient = models.BooleanField(default=False)
    is_agent = models.BooleanField(default=False)

    ## Clc fields about whether the entity is active and its merging status
    is_active = models.BooleanField(default=True)
    merged_with = models.ForeignKey(
        "self", on_delete=models.RESTRICT, null=True
    )
    merged_criteria = models.CharField(max_length=512, null=True)

    ## Relations
    parents = models.ManyToManyField(
        "self", related_name="children", symmetrical=False
    )
    # The organizations that added it in the Data Contribution Hub, as the
    # beneficiary or an intermediary of their supports, when it was missing
    # from TSOSI
    added_in_hub_by = models.ManyToManyField(
        "self", related_name="entities_added_in_hub", symmetrical=False
    )

    class Meta:
        verbose_name_plural = "entities"
        constraints = [
            models.CheckConstraint(
                condition=(  # type: ignore
                    models.Q(merged_with_id__isnull=True)
                    & models.Q(merged_criteria__isnull=True)
                )
                | (
                    models.Q(merged_with_id__isnull=False)
                    & models.Q(merged_criteria__isnull=False)
                ),
                name="entity_merged_with_merged_criteria_consistency",
            ),
            models.CheckConstraint(
                condition=(  # type: ignore
                    models.Q(merged_with_id__isnull=True)
                    | ~models.Q(merged_with_id=models.F("id"))
                ),
                name="entity_not_merged_with_self",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    @property
    def children(self) -> list[Entity]:
        """
        Get all child entity IDs for a given entity ID, recursively.
        """
        all_children = set()
        children_to_process = {self.id}
        while children_to_process:
            current_id = children_to_process.pop()
            direct_children = Entity.objects.filter(
                parents__id=current_id
            ).values_list("id", flat=True)
            for child_id in direct_children:
                if child_id not in all_children:
                    all_children.add(child_id)
                    children_to_process.add(child_id)
        return Entity.objects.filter(id__in=all_children)

    @property
    def transfers(self):
        from .transfer import Transfer

        return Transfer.objects.filter(
            merged_into__isnull=True
        ).filter_by_entity(self)

    @property
    def is_scoss(self) -> bool:
        return (
            hasattr(self, "infrastructure_details")
            and self.infrastructure_details.date_scoss_start is not None
        )

    @property
    def is_posi(self) -> bool:
        return (
            hasattr(self, "infrastructure_details")
            and self.infrastructure_details.posi_url is not None
        )

    def sucessor_or_self(self) -> Entity:
        """
        Return the entity itself if it is active, or its sucessor if it has been merged.
        """
        entity = self
        while entity.merged_with is not None:
            entity = entity.merged_with
        return entity


class InfrastructureDetails(TimestampedModel):
    history = HistoricalRecords()
    entity = models.OneToOneField(
        Entity, on_delete=models.CASCADE, related_name="infrastructure_details"
    )
    infra_finder_url = models.URLField(max_length=256, null=True)
    posi_url = models.URLField(max_length=256, null=True)
    support_url = models.URLField(max_length=256, null=True)

    date_scoss_start = models.DateField(null=True)
    date_scoss_end = models.DateField(null=True)

    legal_entity_wikidata_id = models.TextField(null=True)

    class Meta:
        verbose_name_plural = "infrastructure details"
        constraints = [
            models.CheckConstraint(
                condition=(  # type: ignore
                    models.Q(date_scoss_start__isnull=True)
                    & models.Q(date_scoss_end__isnull=True)
                )
                | (
                    models.Q(date_scoss_start__isnull=False)
                    & models.Q(date_scoss_end__isnull=False)
                ),
                name="infrastructure_details_scoss_dates_coherency_1",
            ),
            models.CheckConstraint(
                condition=(  # type: ignore
                    models.Q(date_scoss_start__isnull=True)
                    & models.Q(date_scoss_end__isnull=True)
                )
                | (models.Q(date_scoss_start__lte=models.F("date_scoss_end"))),
                name="infrastructure_details_scoss_dates_coherency_2",
            ),
        ]


class EntityType(TimestampedModel):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=128)


ENTITY_REQUEST_WIKIPEDIA_EXTRACT = "wikipedia_extract"
ENTITY_REQUEST_WIKIMEDIA_LOGO = "wikimedia_logo"
ENTITY_REQUEST_CHOICES = {
    ENTITY_REQUEST_WIKIPEDIA_EXTRACT: "Wikipedia extract",
    ENTITY_REQUEST_WIKIMEDIA_LOGO: "Wikimedia logo",
}


class EntityRequest(ApiRequest):
    """
    Model to log every external API requests made to enrich the entity
    model.
    """

    entity = models.ForeignKey(
        Entity, null=False, on_delete=models.CASCADE, related_name="requests"
    )
    type = models.CharField(
        choices=ENTITY_REQUEST_CHOICES, null=False, max_length=32
    )

    class Meta(ApiRequest.Meta):
        constraints = [*ApiRequest.Meta.constraints]
        constraints.append(
            models.CheckConstraint(
                condition=models.Q(  # type: ignore
                    type__in=list(ENTITY_REQUEST_CHOICES.keys())
                ),
                name="valid_entity_request_type_choice",
            )
        )


NAME_TYPES = {"label": "label", "alias": "alias", "acronym": "acronym"}


class EntityName(TimestampedModel):
    """
    Stores additional names, aliases, acronyms for entities.
    """

    entity = models.ForeignKey(
        Entity, null=False, on_delete=models.CASCADE, related_name="names"
    )
    type = models.CharField(choices=NAME_TYPES, max_length=32, null=False)
    value = models.CharField(null=False, max_length=256)
    lang = models.CharField(null=True, max_length=2)
    registry = models.ForeignKey(
        Registry,
        null=False,
        on_delete=models.CASCADE,
        related_name="entity_names",
    )
