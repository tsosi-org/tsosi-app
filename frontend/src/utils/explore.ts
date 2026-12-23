/**
 * The Explore page (`/explore`): the infrastructures, and the organizations
 * that support them. The filters live in the URL query.
 */
import type { DeepReadonly } from "vue"
import type { LocationQuery, LocationQueryRaw } from "vue-router"

import type { Entity } from "@/singletons/ref-data"

type ExploreEntity = DeepReadonly<Entity>

export type OrgType =
  | "rpo"
  | "lib_consort"
  | "funder"
  | "company"
  | "infrastructure"
  | "other"

/** The types of the supporters, infrastructures left out. */
export const SUPPORTER_TYPES: { code: OrgType; label: string }[] = [
  { code: "rpo", label: "Research performing organizations" },
  { code: "lib_consort", label: "Library consortia" },
  { code: "funder", label: "Funders" },
  { code: "company", label: "Companies" },
  { code: "other", label: "Other" },
]

const ORG_TYPE_CODES = new Set<string>([
  ...SUPPORTER_TYPES.map((t) => t.code),
  "infrastructure",
])

/** The type of an entity, `other` when it has none yet. */
export function orgType(entity: Pick<Entity, "type">): OrgType {
  return ORG_TYPE_CODES.has(entity.type ?? "")
    ? (entity.type as OrgType)
    : "other"
}

export interface ExploreData {
  /** The beneficiaries of public supports. */
  infrastructures: ExploreEntity[]
  /**
   * The emitters and intermediaries of public supports, the infrastructures
   * that support others left out.
   */
  supporters: ExploreEntity[]
}

function byName(a: ExploreEntity, b: ExploreEntity): number {
  return a.name.localeCompare(b.name)
}

export function buildExploreData(
  entities: DeepReadonly<Record<string, Entity>>,
): ExploreData {
  const all = Object.values(entities) as ExploreEntity[]
  return {
    infrastructures: all.filter((e) => e.is_recipient),
    supporters: all.filter(
      (e) =>
        (e.is_emitter || e.is_agent) &&
        !e.is_recipient &&
        orgType(e) != "infrastructure",
    ),
  }
}

export type ExploreView = "infrastructures" | "supporters"

export interface ExploreFilters {
  view: ExploreView
  /** TSOSI data providers only. */
  provider: boolean
  barcelona: boolean
  search: string
  // Infrastructures
  scoss: boolean
  posi: boolean
  // Supporters
  /** Upper case country codes. */
  countries: string[]
  types: OrgType[]
}

export const NO_FILTERS: ExploreFilters = {
  view: "infrastructures",
  provider: false,
  barcelona: false,
  scoss: false,
  posi: false,
  search: "",
  countries: [],
  types: [],
}

function queryValue(value: LocationQuery[string] | undefined): string {
  return (Array.isArray(value) ? value[0] : value) ?? ""
}

function queryList(value: LocationQuery[string] | undefined): string[] {
  return queryValue(value)
    .split(",")
    .map((v) => v.trim())
    .filter(Boolean)
}

function queryBoolean(value: LocationQuery[string] | undefined): boolean {
  return ["1", "true"].includes(queryValue(value).toLowerCase())
}

export function filtersFromQuery(query: LocationQuery): ExploreFilters {
  const view = queryValue(query.view)
  // Links made before the two views: `role=recipient|emitter`
  const isSupporters =
    view == "supporters" || (!view && query.role == "emitter")
  const types = queryList(query.types)
  return {
    view: isSupporters ? "supporters" : "infrastructures",
    provider: queryBoolean(query.provider),
    barcelona: queryBoolean(query.barcelona),
    scoss: queryBoolean(query.scoss),
    posi: queryBoolean(query.posi),
    search: queryValue(query.q).trim(),
    countries: queryList(query.countries).map((c) => c.toUpperCase()),
    types: SUPPORTER_TYPES.map((t) => t.code).filter((t) => types.includes(t)),
  }
}

/**
 * The query of the filters, keeping the other parameters of `query`. A
 * filter of the other view is dropped.
 */
export function filtersToQuery(
  filters: ExploreFilters,
  query: LocationQuery = {},
): LocationQueryRaw {
  const supporters = filters.view == "supporters"
  const flag = (value: boolean) => (value ? "true" : undefined)
  const list = (value: string[]) =>
    supporters && value.length > 0 ? value.join(",") : undefined
  return {
    ...query,
    role: undefined,
    page: undefined,
    view: supporters ? "supporters" : undefined,
    provider: flag(filters.provider),
    barcelona: flag(filters.barcelona),
    scoss: flag(!supporters && filters.scoss),
    posi: flag(!supporters && filters.posi),
    q: filters.search || undefined,
    countries: list(filters.countries),
    types: list(filters.types),
  }
}

export function filterInfrastructures(
  entities: readonly ExploreEntity[],
  filters: ExploreFilters,
): ExploreEntity[] {
  return entities
    .filter(
      (e) =>
        matchesSearch(e, filters.search) &&
        (!filters.provider || e.is_partner) &&
        (!filters.barcelona || e.is_barcelona) &&
        (!filters.scoss || e.is_scoss) &&
        (!filters.posi || e.is_posi),
    )
    .sort(byName)
}

/** Lower case and without accents, to search names. */
export function normalize(text: string): string {
  return text
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
}

function matchesSearch(entity: ExploreEntity, search: string): boolean {
  return (
    !search ||
    normalize(`${entity.name} ${entity.short_name ?? ""}`).includes(
      normalize(search),
    )
  )
}

type Facet = "countries" | "types"

function matchesSupporter(
  entity: ExploreEntity,
  filters: ExploreFilters,
  ignored?: Facet,
): boolean {
  if (filters.provider && !entity.is_partner) {
    return false
  }
  if (filters.barcelona && !entity.is_barcelona) {
    return false
  }
  if (!matchesSearch(entity, filters.search)) {
    return false
  }
  if (
    ignored != "countries" &&
    filters.countries.length > 0 &&
    !filters.countries.includes(entity.country?.toUpperCase() ?? "")
  ) {
    return false
  }
  if (
    ignored != "types" &&
    filters.types.length > 0 &&
    !filters.types.includes(orgType(entity))
  ) {
    return false
  }
  return true
}

/** TSOSI data providers first, then by name. */
export function filterSupporters(
  entities: readonly ExploreEntity[],
  filters: ExploreFilters,
): ExploreEntity[] {
  return entities
    .filter((e) => matchesSupporter(e, filters))
    .sort((a, b) => Number(b.is_partner) - Number(a.is_partner) || byName(a, b))
}

/**
 * The number of supporters of each country and type, with the other
 * filters: what choosing it would show.
 */
export function supporterFacets(
  entities: readonly ExploreEntity[],
  filters: ExploreFilters,
): { countries: Record<string, number>; types: Record<OrgType, number> } {
  const countries: Record<string, number> = {}
  const types = Object.fromEntries(
    [...ORG_TYPE_CODES].map((t) => [t, 0]),
  ) as Record<OrgType, number>
  for (const entity of entities) {
    const country = entity.country?.toUpperCase()
    if (country && matchesSupporter(entity, filters, "countries")) {
      countries[country] = (countries[country] ?? 0) + 1
    }
    if (matchesSupporter(entity, filters, "types")) {
      types[orgType(entity)] += 1
    }
  }
  return { countries, types }
}
