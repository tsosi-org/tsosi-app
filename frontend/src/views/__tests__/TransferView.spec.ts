import { flushPromises, type VueWrapper } from "@vue/test-utils"
import { afterEach, describe, expect, it, vi } from "vitest"

import { mockApi } from "@/__tests__/api-mock"
import { mountComponent } from "@/__tests__/mount"
import BreadcrumbComponent from "@/components/BreadcrumbComponent.vue"
import SummaryComponent from "@/components/SummaryComponent.vue"
import TransferView from "@/views/TransferView.vue"

// The reference data, loaded once when `ref-data` is imported, holds the
// emitter only: it is mocked before the imports
const { EMITTER, RECIPIENT } = await vi.hoisted(async () => {
  const { mockApi } = await import("@/__tests__/api-mock")
  const { ORG } = await import("@/__tests__/hub-fixtures")
  const EMITTER = { ...ORG, id: "emitter", name: "Emitter" }
  const RECIPIENT = { ...ORG, id: "recipient", name: "Recipient" }
  mockApi({
    "entities/all/": { body: [EMITTER] },
    "static_data/country.json": { body: [] },
    "currencies/": { body: [] },
  })
  return { EMITTER, RECIPIENT }
})

const TRANSFER = {
  id: "transfer",
  emitter_id: "emitter",
  recipient_id: "recipient",
  agent_ids: [],
  source_ids: ["emitter"],
  amount: 3000,
  currency: "EUR",
  date_clc: { value: "2025-12-15", precision: "day" },
}

let wrapper: VueWrapper | null = null

afterEach(() => {
  wrapper?.unmount()
  wrapper = null
  document.body.innerHTML = ""
})

async function mountTransferView(entityResponse: {
  status?: number
  body?: unknown
}) {
  const requests = mockApi({
    "transfers/transfer": { body: TRANSFER },
    "entities/recipient": entityResponse,
  })
  const mounted = await mountComponent(TransferView, {
    route: "/transfers/transfer",
  })
  wrapper = mounted.wrapper as VueWrapper
  await flushPromises()
  return requests
}

describe("TransferView", () => {
  // The reference data can lack an entity of the transfer, e.g. a response
  // of `entities/all/` cached before the entity was added
  it("fetches an entity missing from the reference data", async () => {
    const requests = await mountTransferView({ body: RECIPIENT })
    const entityRoutes = requests
      .map((r) => r.route)
      .filter((r) => r.startsWith("entities/"))
    expect(entityRoutes).toEqual(["entities/recipient"])
    const items = wrapper!.findComponent(BreadcrumbComponent).props("items")
    expect(items.map((i: { label: string }) => i.label)).toEqual([
      "Home",
      "Recipient",
      "transfer",
    ])
    const data = wrapper!.findAllComponents(SummaryComponent)[0].props("data")
    expect(data.emitter.name).toBe(EMITTER.name)
    expect(data.recipient.name).toBe(RECIPIENT.name)
  })

  it("shows the transfer when the missing entity can't be fetched", async () => {
    await mountTransferView({ status: 404 })
    const items = wrapper!.findComponent(BreadcrumbComponent).props("items")
    expect(items.map((i: { label: string }) => i.label)).toEqual([
      "Home",
      "transfer",
    ])
    expect(wrapper!.text()).toContain("Transfer details")
  })
})
