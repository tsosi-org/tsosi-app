import { flushPromises, type VueWrapper } from "@vue/test-utils"
import { afterEach, describe, expect, it } from "vitest"

import { ORG } from "@/__tests__/hub-fixtures"
import { mountComponent } from "@/__tests__/mount"
import EntityCards from "@/components/EntityCards.vue"
import type { Entity } from "@/singletons/ref-data"

let wrapper: VueWrapper | null = null

afterEach(() => {
  wrapper?.unmount()
  wrapper = null
  document.body.innerHTML = ""
})

async function mountCards(
  role: "emitter" | "recipient",
  entity: Entity,
  entities: Entity[] = [ORG as Entity],
) {
  const mounted = await mountComponent(EntityCards, {
    props: { role, entity, entities, transfers: [] },
  })
  wrapper = mounted.wrapper as VueWrapper
  await flushPromises()
  return wrapper.find(".invite-card")
}

describe("EntityCards", () => {
  it("invites the supporters of an infrastructure to provide data", async () => {
    const invite = await mountCards("recipient", ORG as Entity)
    expect(invite.text()).toContain(
      "Your organization supports this infrastructure?",
    )
    expect(invite.attributes("href")).toBe("/new-provider")
  })

  it("invites an institution that isn't a data provider, pre-filled", async () => {
    const entity = { ...ORG, is_partner: false } as Entity
    const invite = await mountCards("emitter", entity)
    expect(invite.text()).toContain("Supporting other infrastructures?")
    expect(invite.attributes("href")).toContain(
      `/new-provider?name=${encodeURIComponent(entity.name).replace(/%20/g, "+")}`,
    )
  })

  it.each(["emitter", "recipient"] as const)(
    "has no invite on the %s side of a data provider",
    async (role) => {
      const entity = { ...ORG, is_partner: true } as Entity
      expect((await mountCards(role, entity)).exists()).toBe(false)
    },
  )

  it("puts the invite in place of the last card of each page", async () => {
    const entities = Array.from(
      { length: 45 },
      (_, i) => ({ ...ORG, id: `e${i}`, name: `Org ${i}` }) as Entity,
    )
    await mountCards("recipient", ORG as Entity, entities)
    const grid = wrapper!.find(".entities-grid")
    expect(grid.findAll(".container")).toHaveLength(39)
    expect(grid.element.lastElementChild!.className).toContain("invite-card")
    expect(wrapper!.find(".p-paginator").exists()).toBe(true)
  })

  it("shows the invite alone without any card", async () => {
    const invite = await mountCards("recipient", ORG as Entity, [])
    expect(invite.exists()).toBe(true)
    expect(wrapper!.findAll(".entities-grid > .container")).toHaveLength(0)
  })
})
