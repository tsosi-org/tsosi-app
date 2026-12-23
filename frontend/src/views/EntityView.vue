<script setup lang="ts">
import {
  nextTick,
  onBeforeMount,
  ref,
  shallowRef,
  type DeepReadonly,
  type Ref,
  type ShallowRef,
} from "vue"
import { useRoute, useRouter } from "vue-router"
import Tab from "primevue/tab"
import TabList from "primevue/tablist"
import TabPanel from "primevue/tabpanel"
import TabPanels from "primevue/tabpanels"
import Tabs from "primevue/tabs"
import { computed, watch } from "vue"

import Loader from "@/components/atoms/LoaderAtom.vue"
import Message from "@/components/atoms/MessageAtom.vue"
import NotFound from "@/components/atoms/NotFound.vue"
import EntityData from "@/components/EntityData.vue"
import EntityMeta from "@/components/EntityMeta.vue"
import EntityTabIntro from "@/components/EntityTabIntro.vue"
import EntityViz from "@/components/EntityViz.vue"
import {
  getEntityDetails,
  getEntityPreview,
  getEntitySummary,
  getTransfers,
  resolveEntityRoute,
  type EntityDetails,
  type PreviewReason,
  type Transfer,
} from "@/singletons/ref-data"
import {
  canEditEntity,
  loadSession,
  mayHaveSession,
} from "@/singletons/hub-session"
import { formatDateWithPrecision } from "@/utils/data-utils"
import {
  changeCanonicalUrl,
  changeMetaDescription,
  changeMetaTitle,
} from "@/utils/seo"
import { getEntityUrl, getHubEntityRef } from "@/utils/url-utils"

const route = useRoute()
const router = useRouter()
const entity: ShallowRef<EntityDetails | null> = shallowRef(null)
const transfers: ShallowRef<Transfer[] | null> = shallowRef(null)
const loading = ref(true)
// Set when the entity is not on the public site yet: the page is a preview,
// for its members and the TSOSI team only.
const previewReason: Ref<PreviewReason | null> = ref(null)
// The profile is edited in the Hub's "Public page" tab: a button leads there,
// for the entity's members and the TSOSI team
const hubLink = computed(() =>
  entity.value != null && canEditEntity(entity.value.id)
    ? {
        name: "hub-home",
        params: { entityId: getHubEntityRef(entity.value) },
        query: { tab: "page" },
      }
    : undefined,
)

const entityName = computed(
  () => entity.value?.short_name || entity.value?.name,
)
const showCharts = computed(
  () => !entity.value?.is_recipient || entity.value.is_partner,
)
const tabs = computed(() => {
  const e = entity.value
  if (!e) {
    return []
  }
  return [
    e.is_recipient && "supporters",
    e.is_emitter && "infrastructures",
    showCharts.value && "charts",
    "data",
  ].filter((tab): tab is string => !!tab)
})
const activeTab = computed(() => {
  const hash = route.hash.slice(1)
  return tabs.value.includes(hash) ? hash : tabs.value[0]
})

function selectTab(tab: string | number) {
  router.replace({ query: route.query, hash: `#${tab}` })
}

async function scrollToTabs() {
  if (!tabs.value.includes(route.hash.slice(1))) {
    return
  }
  await nextTick()
  document.getElementById("entity-data")?.scrollIntoView()
}

const transferDirection = computed(() => {
  if (entity.value?.is_recipient && entity.value.is_emitter) {
    return "received or made by"
  }
  return entity.value?.is_recipient ? "received by" : "made by"
})

const previewMessages: Record<PreviewReason, string> = {
  to_check:
    "It will be published once the TSOSI team has added the infrastructure to its scope.",
  out_of_scope: "The infrastructure is not in TSOSI's scope.",
  no_public_support:
    "It will be published with the organization's first public support.",
}

function redirectToTsosiId(
  identifiers: DeepReadonly<EntityDetails["identifiers"]> | undefined,
): boolean {
  const tsosiId = identifiers?.find((i) => i.registry === "tsosi")?.value
  if (!tsosiId || tsosiId === route.params.id) {
    return false
  }
  router.replace({
    name: "entity",
    params: { id: tsosiId },
    query: route.query,
    hash: route.hash,
  })
  return true
}

onBeforeMount(async () => {
  const id = route.params.id as string
  const entityId = resolveEntityRoute(id)
  const result = entityId ? getEntitySummary(entityId) : undefined
  if (redirectToTsosiId(result?.identifiers)) {
    return
  }
  const checkSession = mayHaveSession()
  const details = await getEntityDetails(result?.id ?? id)
  if (
    result == null &&
    details != null &&
    redirectToTsosiId(details.identifiers)
  ) {
    return
  }
  if (details != null) {
    entity.value = details as EntityDetails
  } else if (result == null && checkSession && (await loadSession())) {
    await loadPreview(route.params.id as string)
  }
  loading.value = false
  scrollToTabs()
  if (checkSession) {
    await loadSession()
  }
})

async function loadPreview(id: string) {
  const preview = await getEntityPreview(id)
  if (preview) {
    entity.value = preview.entity
    previewReason.value = preview.reason
  }
}

watch(entity, onEntityChange)

async function onEntityChange() {
  if (!entity.value) {
    return
  }
  if (previewReason.value) {
    changeMetaTitle(`${entity.value.name} (preview)`)
    transfers.value = []
    return
  }
  changeMetaTitle(entity.value.name)
  const desc = entity.value.is_recipient
    ? `Explore the funding made to sustain ${entity.value.name}`
    : `Explore the funding performed by ${entity.value.name}`
  changeMetaDescription(desc)
  changeCanonicalUrl(getEntityUrl(entity.value))
  transfers.value = await getTransfers(entity.value)
}
</script>

<template>
  <Loader v-if="loading" width="150px"></Loader>
  <NotFound v-else-if="!entity"></NotFound>
  <div class="container" v-else>
    <div class="regular-content">
      <Message v-if="previewReason" severity="warn" class="preview-banner">
        <strong>Preview: this page isn't public yet.</strong>
        {{ previewMessages[previewReason] }} Only the organization's members and
        the TSOSI team can see it.
      </Message>
      <EntityMeta :entity="entity as EntityDetails" :hub-link="hubLink" />
      <template v-if="previewReason"></template>
      <Tabs
        lazy
        :value="activeTab"
        @update:value="selectTab"
        v-else
        id="entity-data"
      >
        <TabList class="tab-list">
          <Tab value="supporters" as="button" v-if="entity.is_recipient">
            <span class="tab-header">
              <font-awesome-icon
                class="icon"
                :icon="['fas', 'building-columns']"
              />
              <span>Supporters</span>
            </span>
          </Tab>
          <Tab value="infrastructures" as="button" v-if="entity.is_emitter">
            <span class="tab-header">
              <font-awesome-icon class="icon" :icon="['fas', 'house']" />
              <span>Infrastructures supported</span>
            </span>
          </Tab>
          <Tab value="charts" as="button" v-if="showCharts">
            <span class="tab-header">
              <font-awesome-icon class="icon" :icon="['fas', 'chart-column']" />
              <span>Charts</span>
            </span>
          </Tab>
          <Tab value="data" as="button">
            <span class="tab-header">
              <font-awesome-icon class="icon" :icon="['fas', 'list-ul']" />
              <span>Data</span>
            </span>
          </Tab>
          <div v-if="entity.date_data_update" class="data-update-date">
            <span>
              Last data update:
              {{ formatDateWithPrecision(entity.date_data_update, "day") }}
            </span>
          </div>
        </TabList>
        <TabPanels>
          <TabPanel value="supporters">
            <EntityTabIntro :entity="entity">
              Institutions that have financially supported {{ entityName }}
            </EntityTabIntro>
            <EntityViz
              :entity="entity"
              :transfers="transfers"
              cards
              role="recipient"
            />
          </TabPanel>
          <TabPanel value="infrastructures">
            <EntityTabIntro :entity="entity">
              Open science infrastructures financially supported by
              {{ entityName }}
            </EntityTabIntro>
            <EntityViz
              :entity="entity"
              :transfers="transfers"
              cards
              role="emitter"
            />
          </TabPanel>
          <TabPanel value="charts">
            <EntityTabIntro :entity="entity">
              Overview of the supports
              {{ entity.is_recipient ? "received by" : "made by" }}
              {{ entityName }}
            </EntityTabIntro>
            <EntityViz :entity="entity" :transfers="transfers" />
          </TabPanel>
          <TabPanel value="data">
            <EntityData :entity="entity" :transfers="transfers">
              <EntityTabIntro :entity="entity">
                Each line is a financial support {{ transferDirection }}
                {{ entityName }}
              </EntityTabIntro>
            </EntityData>
          </TabPanel>
        </TabPanels>
      </Tabs>
    </div>
  </div>
</template>

<style scoped>
#entity-data {
  scroll-margin-top: calc(var(--header-height) + 1rem);
}

.preview-banner {
  margin-bottom: 1rem;
}

.tab-header {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  gap: 0.6em;
  align-items: center;
  font-size: var(--text-md);
}

.data-update-date {
  display: flex;
  margin-left: auto;
  padding-left: 1em;
  white-space: nowrap;
  font-size: var(--text-sm);
  color: var(--p-tabs-tab-hover-color);
  align-items: center;
}

.tab-intro :deep(a) {
  text-decoration: underline;
}

.data-chart-panel {
  width: 100%;
  padding: 1em 0;

  & > * {
    margin-bottom: 4rem;
  }
}

.dataviz-wrapper {
  width: 100%;
  overflow-x: auto;
}
</style>
