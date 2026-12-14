import { afterEach, expect, it, vi } from "vitest"
import { nextTick } from "vue"

import { mountComponent } from "@/__tests__/mount"
import ProvideView from "@/views/ProvideView.vue"

afterEach(() => {
  Reflect.deleteProperty(navigator, "clipboard")
  document.body.innerHTML = ""
})

it("copies the link to a panel", async () => {
  const writeText = vi.fn()
  Object.defineProperty(navigator, "clipboard", {
    value: { writeText },
    configurable: true,
  })
  const { wrapper } = await mountComponent(ProvideView, {
    route: "/pages/new-provider",
  })

  const panels = wrapper.findAll(".p-accordionpanel")
  expect(panels.length).toBeGreaterThan(0)
  for (const panel of panels) {
    const link = panel.get(".copy-link a")
    expect(link.attributes("href")).toBe(`#${panel.attributes("id")}`)
  }

  const scope = wrapper.get("#scope")
  await scope.get(".copy-link a").trigger("click")
  await nextTick()
  expect(writeText).toHaveBeenCalledWith(
    expect.stringMatching(/^http[^#]*#scope$/),
  )
  expect(scope.get(".copy-link").text()).toContain("Copied")
})
