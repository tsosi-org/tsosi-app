import { flushPromises, type VueWrapper } from "@vue/test-utils"
import { afterEach, describe, expect, it } from "vitest"

import { hubBackend } from "@/__tests__/hub-backend"
import { mountComponent } from "@/__tests__/mount"
import EntityMeta from "@/components/EntityMeta.vue"
import { loadSession } from "@/singletons/hub-session"
import HubView from "@/views/HubView.vue"

let wrapper: VueWrapper | null = null

afterEach(() => {
  wrapper?.unmount()
  wrapper = null
  document.body.innerHTML = ""
})

describe("HubView public page tab", () => {
  it("shows the profile", async () => {
    hubBackend()
    await loadSession(true)
    const mounted = await mountComponent(HubView, {
      route: "/hub/T123456?tab=page",
      stubs: { HubSupports: true },
    })
    wrapper = mounted.wrapper as VueWrapper
    await flushPromises()
    const page = wrapper.find("section.profile")
    expect(page.exists()).toBe(true)
    expect(page.findComponent(EntityMeta).exists()).toBe(true)
  })

  it.each([
    [
      "/hub/T123456",
      /^These are all the support we currently list for your organization\. You can/,
    ],
    [
      "/hub/T123456?tab=page",
      /^This is how your organization appears publicly on TSOSI/,
    ],
  ])("explains what a member can do in %s", async (route, intro) => {
    hubBackend()
    await loadSession(true)
    const mounted = await mountComponent(HubView, {
      route,
      stubs: { HubSupports: true },
    })
    wrapper = mounted.wrapper as VueWrapper
    await flushPromises()
    expect(wrapper.find(".p-tabpanel-active .tab-intro").text()).toMatch(intro)
  })
})
