import { describe, expect, it } from "vitest"

import type { Entity } from "@/singletons/ref-data"
import {
  buildExploreData,
  filterInfrastructures,
  filtersFromQuery,
  filtersToQuery,
  filterSupporters,
  NO_FILTERS,
  supporterFacets,
  type ExploreFilters,
} from "@/utils/explore"

function entity(id: string, values: Partial<Entity> = {}): Entity {
  return {
    id,
    name: id,
    identifiers: [],
    is_partner: false,
    is_emitter: false,
    is_agent: false,
    is_recipient: false,
    is_scoss: false,
    is_posi: false,
    is_barcelona: false,
    ...values,
  }
}

const supporter = (id: string, values: Partial<Entity> = {}) =>
  entity(id, { is_emitter: true, ...values })

const ENTITIES: Record<string, Entity> = Object.fromEntries(
  [
    entity("DOAJ", {
      type: "infrastructure",
      is_recipient: true,
      is_scoss: true,
      is_partner: true,
    }),
    entity("arXiv", { type: "infrastructure", is_recipient: true }),
    // An infrastructure that supports another: not a supporter
    entity("PCI", { type: "infrastructure", is_emitter: true }),
    supporter("UGA", { type: "rpo", country: "FR", is_barcelona: true }),
    supporter("Lille", { type: "rpo", country: "FR", is_partner: true }),
    supporter("MIT", { type: "rpo", country: "US" }),
    supporter("NSF", { type: "funder", country: "US" }),
    // Only an intermediary, without type yet
    entity("Couperin", { country: "FR", is_agent: true }),
    // A partner without public support
    entity("Partner", { type: "rpo", is_partner: true }),
  ].map((e) => [e.id, e]),
)

const DATA = buildExploreData(ENTITIES)

function filters(values: Partial<ExploreFilters>): ExploreFilters {
  return { ...NO_FILTERS, ...values }
}

describe("buildExploreData", () => {
  it("splits infrastructures and supporters", () => {
    expect(DATA.infrastructures.map((e) => e.id).sort()).toEqual([
      "DOAJ",
      "arXiv",
    ])
    expect(DATA.supporters.map((e) => e.id).sort()).toEqual([
      "Couperin",
      "Lille",
      "MIT",
      "NSF",
      "UGA",
    ])
  })
})

describe("filtersFromQuery / filtersToQuery", () => {
  it("reads the filters", () => {
    expect(
      filtersFromQuery({
        view: "supporters",
        countries: "fr",
        types: "funder,rpo,infrastructure,unknown",
        q: " lille ",
        provider: "true",
      }),
    ).toEqual(
      filters({
        view: "supporters",
        countries: ["FR"],
        types: ["rpo", "funder"],
        search: "lille",
        provider: true,
      }),
    )
    expect(filtersFromQuery({})).toEqual(NO_FILTERS)
  })

  it("reads the links made before the two views", () => {
    expect(filtersFromQuery({ role: "emitter" }).view).toBe("supporters")
    expect(filtersFromQuery({ role: "recipient" }).view).toBe("infrastructures")
  })

  it("writes only the filters of the view shown", () => {
    const both = filters({ scoss: true, countries: ["FR"], provider: true })
    expect(filtersToQuery(both, { role: "emitter", utm: "x" })).toEqual({
      utm: "x",
      role: undefined,
      page: undefined,
      view: undefined,
      provider: "true",
      barcelona: undefined,
      scoss: "true",
      posi: undefined,
      q: undefined,
      countries: undefined,
      types: undefined,
    })
    expect(filtersToQuery({ ...both, view: "supporters" })).toMatchObject({
      view: "supporters",
      scoss: undefined,
      countries: "FR",
    })
  })
})

describe("filterInfrastructures", () => {
  it("sorts by name and filters labels", () => {
    const ids = (f: ExploreFilters) =>
      filterInfrastructures(DATA.infrastructures, f).map((e) => e.id)
    expect(ids(NO_FILTERS)).toEqual(["arXiv", "DOAJ"])
    expect(ids(filters({ scoss: true }))).toEqual(["DOAJ"])
    expect(ids(filters({ provider: true, posi: true }))).toEqual([])
    expect(ids(filters({ search: "arx" }))).toEqual(["arXiv"])
  })
})

describe("filterSupporters", () => {
  const ids = (f: Partial<ExploreFilters>) =>
    filterSupporters(DATA.supporters, filters(f)).map((e) => e.id)

  it("sorts TSOSI data providers first, then by name", () => {
    expect(ids({})).toEqual(["Lille", "Couperin", "MIT", "NSF", "UGA"])
  })

  it("filters by country, type, search and label", () => {
    expect(ids({ countries: ["US"], types: ["rpo"] })).toEqual(["MIT"])
    // Without type: other
    expect(ids({ types: ["other"] })).toEqual(["Couperin"])
    expect(ids({ search: "LIL" })).toEqual(["Lille"])
    expect(ids({ barcelona: true })).toEqual(["UGA"])
  })

  it("counts each facet with the other filters", () => {
    const facets = supporterFacets(
      DATA.supporters,
      filters({ countries: ["FR"], types: ["rpo"] }),
    )
    expect(facets.countries).toEqual({ FR: 2, US: 1 })
    expect(facets.types).toMatchObject({ rpo: 2, other: 1, funder: 0 })
  })
})
