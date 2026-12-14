import { describe, expect, it } from "vitest"

import { apiUrl } from "@/services/api"

describe("apiUrl", () => {
  it("is absolute, with the params", () => {
    const expected = `${window.location.origin}/api/transfers/?entity_id=a`
    expect(apiUrl("transfers/", { entity_id: "a" })).toBe(expected)
    expect(apiUrl("/transfers/", { entity_id: "a" })).toBe(expected)
  })
})
