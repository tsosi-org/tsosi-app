<script lang="ts" setup>
import Checkbox from "primevue/checkbox"
import IconField from "primevue/iconfield"
import InputIcon from "primevue/inputicon"
import InputText from "primevue/inputtext"
import MultiSelect from "primevue/multiselect"
import Paginator from "primevue/paginator"
import { computed, onMounted, ref, watch, type DeepReadonly } from "vue"
import { useRoute, useRouter } from "vue-router"

import LoaderAtom from "@/components/atoms/LoaderAtom.vue"
import TsosiIconAtom from "@/components/atoms/TsosiIconAtom.vue"
import ExploreCard from "@/components/explore/ExploreCard.vue"
import { getCountries, getEntities, type Country } from "@/singletons/ref-data"
import { getCountryIcon } from "@/utils/data-utils"
import {
  buildExploreData,
  filterInfrastructures,
  filtersFromQuery,
  filtersToQuery,
  filterSupporters,
  NO_FILTERS,
  supporterFacets,
  SUPPORTER_TYPES,
  type ExploreData,
  type ExploreFilters,
  type ExploreView,
} from "@/utils/explore"

/** Supporters per page */
const PAGE_SIZE = 70

const route = useRoute()
const router = useRouter()

const data = ref<ExploreData | null>(null)
const countries = ref<DeepReadonly<Record<string, Country>>>({})
const loading = ref(true)
const failed = ref(false)
/** Index of the first supporter of the page */
const first = ref(0)
/** On small screens, the filters are folded. */
const facetsOpen = ref(false)

onMounted(async () => {
  const [entities, countryData] = await Promise.all([
    getEntities(),
    getCountries(),
  ])
  loading.value = false
  if (!entities) {
    failed.value = true
    return
  }
  data.value = buildExploreData(entities)
  countries.value = countryData ?? {}
})

/** The filters live in the URL query. */
const filters = computed(() => filtersFromQuery(route.query))
const isSupporters = computed(() => filters.value.view == "supporters")

function setFilters(changes: Partial<ExploreFilters>) {
  void router.replace({
    query: filtersToQuery({ ...filters.value, ...changes }, route.query),
    hash: route.hash,
  })
}

function filterModel<K extends keyof ExploreFilters>(key: K) {
  return computed({
    get: () => filters.value[key],
    set: (value: ExploreFilters[K]) => setFilters({ [key]: value }),
  })
}

const provider = filterModel("provider")
const barcelona = filterModel("barcelona")
const scoss = filterModel("scoss")
const posi = filterModel("posi")
const selectedCountries = filterModel("countries")
const types = filterModel("types")

function setView(view: ExploreView) {
  // The labels are kept, the search is not
  setFilters({ view, search: "" })
}

// The search box writes to the URL once typing pauses
const searchInput = ref(filters.value.search)
let searchTimer: ReturnType<typeof setTimeout> | undefined
watch(searchInput, (value) => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => setFilters({ search: value.trim() }), 250)
})
watch(
  () => filters.value.search,
  (value) => {
    if (value != searchInput.value.trim()) {
      clearTimeout(searchTimer)
      searchInput.value = value
    }
  },
)

watch(
  () => JSON.stringify(filters.value),
  () => {
    first.value = 0
  },
)

const infrastructures = computed(() =>
  data.value
    ? filterInfrastructures(data.value.infrastructures, filters.value)
    : [],
)
const supporters = computed(() =>
  data.value ? filterSupporters(data.value.supporters, filters.value) : [],
)
const results = computed(() =>
  isSupporters.value ? supporters.value : infrastructures.value,
)
const facets = computed(() =>
  supporterFacets(data.value?.supporters ?? [], filters.value),
)

const totals = computed(() => {
  const supporters = data.value?.supporters ?? []
  return {
    infrastructures: data.value?.infrastructures.length ?? 0,
    supporters: supporters.length,
    countries: new Set(supporters.map((e) => e.country).filter(Boolean)).size,
  }
})

const countryOptions = computed(() => {
  const codes = new Set(
    (data.value?.supporters ?? [])
      .map((e) => e.country?.toUpperCase())
      .filter((c): c is string => !!c),
  )
  return [...codes]
    .map((code) => ({
      code,
      name: countries.value[code]?.name ?? code,
      count: facets.value.countries[code] ?? 0,
    }))
    .sort((a, b) => b.count - a.count || a.name.localeCompare(b.name))
})

/** The filters set in the folded panel, on small screens. */
const activeFacetCount = computed(() => {
  const f = filters.value
  const labels = [f.provider, f.barcelona]
  if (!isSupporters.value) {
    labels.push(f.scoss, f.posi)
  }
  return (
    labels.filter(Boolean).length +
    (isSupporters.value ? f.countries.length + f.types.length : 0)
  )
})

const hasFilters = computed(
  () => !!filters.value.search || activeFacetCount.value > 0,
)

function clearFilters() {
  setFilters({ ...NO_FILTERS, view: filters.value.view })
}

function onPageChange() {
  window.scrollTo({ top: 0, behavior: "smooth" })
}

const format = (n: number) => n.toLocaleString("en-US")
</script>

<template>
  <div class="container wide explore">
    <header class="explore-header">
      <h1 class="title">
        Explore the funding network of open science infrastructure
      </h1>
      <p
        v-if="data"
        class="view-sentence"
        role="tablist"
        aria-label="What to explore"
      >
        <button
          type="button"
          role="tab"
          class="view-link"
          :class="{ active: !isSupporters }"
          :aria-selected="!isSupporters"
          @click="setView('infrastructures')"
        >
          {{ format(totals.infrastructures) }} infrastructures
        </button>
        supported by
        <button
          type="button"
          role="tab"
          class="view-link"
          :class="{ active: isSupporters }"
          :aria-selected="isSupporters"
          @click="setView('supporters')"
        >
          {{ format(totals.supporters) }} organizations
        </button>
        in {{ format(totals.countries) }} countries
      </p>
    </header>

    <div v-if="loading" class="loading"><LoaderAtom /></div>
    <p v-else-if="failed" class="empty">
      The data could not be loaded. Please try again later.
    </p>

    <section v-else class="explore-layout" role="tabpanel">
      <aside class="facets" aria-label="Filters">
        <IconField>
          <InputIcon
            ><font-awesome-icon :icon="['fas', 'magnifying-glass']"
          /></InputIcon>
          <InputText
            v-model="searchInput"
            :placeholder="
              isSupporters ? 'Search a supporter' : 'Search an infrastructure'
            "
            :aria-label="
              isSupporters ? 'Search a supporter' : 'Search an infrastructure'
            "
            class="search"
          />
        </IconField>

        <button
          type="button"
          class="facets-toggle"
          :aria-expanded="facetsOpen"
          @click="facetsOpen = !facetsOpen"
        >
          <font-awesome-icon :icon="['fas', 'filter']" />
          Filters<template v-if="activeFacetCount > 0">
            ({{ activeFacetCount }})</template
          >
          <font-awesome-icon
            :icon="['fas', facetsOpen ? 'chevron-up' : 'chevron-down']"
          />
        </button>

        <div class="facet-body" :class="{ open: facetsOpen }">
          <template v-if="isSupporters">
            <div class="facet">
              <h2 class="facet-title">Country</h2>
              <MultiSelect
                v-model="selectedCountries"
                :options="countryOptions"
                optionLabel="name"
                optionValue="code"
                placeholder="Any country"
                display="chip"
                filter
                :showToggleAll="false"
                class="facet-select"
              >
                <template #option="{ option }">
                  <span class="option">
                    <img :src="getCountryIcon(option.code)" alt="" />
                    {{ option.name }}
                    <span class="facet-count">{{ option.count }}</span>
                  </span>
                </template>
              </MultiSelect>
            </div>

            <div class="facet">
              <h2 class="facet-title">Type</h2>
              <label
                v-for="type in SUPPORTER_TYPES"
                :key="type.code"
                class="check"
                :class="{ disabled: facets.types[type.code] == 0 }"
              >
                <Checkbox v-model="types" :value="type.code" />
                {{ type.label }}
                <span class="facet-count">{{
                  format(facets.types[type.code])
                }}</span>
              </label>
            </div>
          </template>

          <div class="facet">
            <h2 class="facet-title">Labels</h2>
            <label class="check">
              <Checkbox v-model="provider" binary />
              <TsosiIconAtom /> TSOSI data provider
            </label>
            <template v-if="!isSupporters">
              <label class="check">
                <Checkbox v-model="scoss" binary />
                <img src="@/assets/img/scoss_icon.png" alt="" />
                SCOSS selected
              </label>
              <label class="check">
                <Checkbox v-model="posi" binary />
                <img src="@/assets/img/posi_icon.ico" alt="" />
                POSI adopter
              </label>
            </template>
            <label class="check">
              <Checkbox v-model="barcelona" binary />
              <img src="@/assets/img/barcelona_icon.jpg" alt="" />
              Barcelona Declaration
            </label>
          </div>

          <button
            v-if="hasFilters"
            class="clear"
            type="button"
            @click="clearFilters"
          >
            <font-awesome-icon :icon="['fas', 'xmark']" /> Clear filters
          </button>
        </div>
      </aside>

      <div class="results">
        <div class="card-grid">
          <ExploreCard
            v-for="entity in isSupporters
              ? supporters.slice(first, first + PAGE_SIZE)
              : infrastructures"
            :key="entity.id"
            :entity="entity"
          />
        </div>

        <p v-if="results.length == 0" class="empty">
          No {{ isSupporters ? "supporter" : "infrastructure" }} matches these
          filters.
        </p>
        <Paginator
          v-if="isSupporters && supporters.length > PAGE_SIZE"
          v-model:first="first"
          :rows="PAGE_SIZE"
          :totalRecords="supporters.length"
          class="paginator"
          @page="onPageChange"
        />
      </div>
    </section>
  </div>
</template>

<style scoped>
.explore {
  padding-bottom: 60px;
}

.explore-header {
  text-align: center;
  padding-top: 30px;
  margin-bottom: 36px;
}

.title {
  text-transform: none;
  font-size: var(--text-2xl);
  max-width: 800px;
  margin: 0 auto 14px;
}

/* The two views, as links in the sentence */
.view-sentence {
  margin: 0;
  font-size: var(--text-lg);
  line-height: 1.8;
  color: var(--p-neutral-600);
}

.view-link {
  padding: 0 2px;
  border: none;
  border-bottom: 3px solid var(--p-neutral-200);
  background: none;
  font: inherit;
  font-weight: 700;
  color: var(--p-neutral-500);
  cursor: pointer;
  transition:
    color 0.15s,
    border-color 0.15s;
}

.view-link:hover {
  color: var(--p-primary-800);
  border-bottom-color: var(--p-primary-300);
}

.view-link.active {
  color: var(--p-primary-800);
  border-bottom-color: var(--color-target);
}

.loading {
  position: relative;
  min-height: 200px;
}

.empty {
  text-align: center;
  color: var(--p-neutral-600);
  padding: 40px 0;
}

.explore-layout {
  display: grid;
  grid-template-columns: 240px minmax(0, 1fr);
  gap: 32px;
  align-items: start;
}

/* Filters */
.facets {
  position: sticky;
  top: 20px;
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.facets-toggle {
  display: none;
}

.facet-body {
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.search,
.facet-select {
  width: 100%;
}

.facet {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.facet-title {
  margin: 0;
  font-family: Mount;
  font-size: var(--text-sm);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--p-primary-800);
}

.check {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--text-sm);
  cursor: pointer;
}

.check.disabled {
  color: var(--p-neutral-400);
}

.check img,
.check :deep(.tsosi-icon) {
  height: 1.1em;
  width: 1.1em;
}

.facet-count {
  margin-left: auto;
  font-size: var(--text-xs);
  color: var(--p-neutral-500);
}

.option {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.option img {
  width: 18px;
  height: 18px;
  object-fit: contain;
}

.clear {
  align-self: flex-start;
  border: none;
  background: none;
  padding: 0;
  font-size: var(--text-sm);
  color: var(--p-primary-700);
  cursor: pointer;
}

.clear:hover {
  text-decoration: underline;
}

/* Results */

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
  gap: 16px;
}

.paginator {
  margin-top: 24px;
}

@media screen and (max-width: 900px) {
  .explore-layout {
    grid-template-columns: minmax(0, 1fr);
    gap: 20px;
  }

  .facets {
    position: static;
    gap: 12px;
  }

  .facets-toggle {
    display: flex;
    align-items: center;
    gap: 8px;
    align-self: flex-start;
    padding: 8px 14px;
    border: 1px solid var(--p-neutral-300);
    border-radius: 6px;
    background: none;
    font-size: var(--text-sm);
    font-weight: 600;
    color: var(--p-primary-800);
    cursor: pointer;
  }

  .facet-body:not(.open) {
    display: none;
  }

  .facet-body.open {
    padding: 8px 0 12px;
  }
}

@media screen and (max-width: 700px) {
  .view-sentence {
    font-size: var(--text-md);
  }

  .card-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }
}
</style>
