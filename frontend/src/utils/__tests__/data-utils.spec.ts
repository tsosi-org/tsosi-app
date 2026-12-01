import { describe, expect, it } from "vitest"

import { formatValue } from "@/utils/data-utils"

describe("formatValue", () => {
  it.each([
    [1500, "1 500"],
    [1234.5, "1 235"],
    [99.49, "99"],
  ])("shows public number %s without decimals", (value, expected) => {
    expect(formatValue(value, "number")).toBe(expected.replace(/ /g, " "))
  })

  it("shows the decimals of a decimal number, as in the Hub", () => {
    expect(formatValue(1234.5, "decimal")).toBe("1\u202f234,5")
  })

  it("keeps the decimals in CSV exports", () => {
    expect(formatValue(1234.5, "number", "csv")).toBe("1234.5")
  })
})
