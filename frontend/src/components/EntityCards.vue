<script setup lang="ts">
import DataView from "primevue/dataview"
import { computed, onMounted, ref, type Ref } from "vue"

import Loader from "@/components/atoms/LoaderAtom.vue"
import EntityCard from "@/components/EntityCard.vue"
import { type Entity, type Transfer } from "@/singletons/ref-data"
import { getRorUrl } from "@/utils/url-utils"

const props = defineProps<{
  role: "emitter" | "recipient"
  entity: Entity
  entities: Entity[]
  transfers: Transfer[] | null
  disableExport?: boolean
}>()

const invite = computed(() => {
  if (props.entity.is_partner) {
    return null
  }
  if (props.role == "recipient") {
    return {
      title: "Your organization supports this infrastructure?",
      to: { path: "/new-provider" },
    }
  }
  const ror = props.entity.identifiers.find((id) => id.registry == "ror")
  return {
    title: "Supporting other infrastructures?",
    to: {
      path: "/new-provider",
      query: {
        name: props.entity.name,
        ror_url: ror ? getRorUrl(ror.value) : undefined,
      },
    },
  }
})
const rows = computed(() => (invite.value ? 39 : 40))

const amounts: Ref<Record<string, Record<string, number>> | null> = ref(null)
const loading = ref(true)

onMounted(async () => {
  await loadData()
  loading.value = false
})

async function loadData() {
  if (!props.transfers) {
    return
  }
  amounts.value = props.transfers
    .filter(
      (transfer) =>
        transfer.amounts_clc && transfer.recipient_id != props.entity.id,
    )
    .reduce((acc: any, transfer) => {
      const entityId =
        props.role == "emitter" ? transfer.recipient_id : transfer.emitter_id
      if (acc[entityId] === undefined) {
        acc[entityId] = { ...transfer.amounts_clc }
      } else {
        for (const currency in transfer.amounts_clc) {
          if (acc[entityId][currency]) {
            acc[entityId][currency] += transfer.amounts_clc[currency]
          } else {
            delete acc[entityId][currency]
          }
        }
      }
      if (transfer.date_clc.dateObj) {
        acc[entityId]["since"] = Math.min(
          acc[entityId]["since"] || new Date().getUTCFullYear(),
          transfer.date_clc.dateObj?.getUTCFullYear() ||
            new Date().getUTCFullYear(),
        )
      }
      return acc
    }, {})
}

const sortedEntities = computed(() =>
  [...props.entities].sort((a, b) => {
    // Sort by is_partner, has logo, and name
    const scoreA = (a.is_partner ? 3 : 0) + (a.logo ? 2 : 0)
    const scoreB = (b.is_partner ? 3 : 0) + (b.logo ? 2 : 0)
    return scoreB - scoreA + a.name.localeCompare(b.name)
  }),
)
</script>

<template>
  <div class="chart-wrapper">
    <div class="container">
      <Loader v-if="loading" width="200px" />
      <DataView
        v-else
        :value="sortedEntities"
        layout="grid"
        dataKey="id"
        :paginator="sortedEntities.length > rows"
        :rows="rows"
        class="entity-dataview"
      >
        <template #grid="slotProps">
          <div class="entities-grid">
            <EntityCard
              v-for="entity in slotProps.items"
              :key="entity.id"
              :entity="entity"
            />
            <RouterLink v-if="invite" :to="invite.to" class="invite-card">
              <span class="invite-title">{{ invite.title }}</span>
              <span class="invite-action">Make it visible!</span>
            </RouterLink>
          </div>
        </template>
        <!-- No card: the invitation alone -->
        <template #empty>
          <div class="entities-grid">
            <RouterLink v-if="invite" :to="invite.to" class="invite-card">
              <span class="invite-title">{{ invite.title }}</span>
              <span class="invite-action">Make it visible!</span>
            </RouterLink>
          </div>
        </template>
      </DataView>
    </div>
  </div>
</template>

<style scoped>
.entity-dataview {
  width: 100%;
}

/* Small cards from the left, as on the Explore page */
.entities-grid {
  --card-min-width: 150px;
  width: 100%;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(var(--card-min-width), 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

.entities-grid > .container {
  width: 100%;
  height: auto;
  aspect-ratio: 1;
}

.invite-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.5em;
  aspect-ratio: 1;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
  padding: 1.5rem 1rem;
  line-height: 1.3;
  border: 1px dashed var(--p-neutral-400);
  border-radius: var(--card-radius);
  text-align: center;
  text-decoration: none;
  color: var(--p-neutral-600);
  transition: border-color 0.2s ease;
}

.invite-card:hover {
  border-color: var(--card-border-color-hover);
}

.invite-title {
  font-size: var(--text-sm);
}

.invite-action {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--p-primary-color);
}

@media screen and (max-width: 700px) {
  .entities-grid {
    --card-min-width: 110px;
    gap: 8px;
  }

  .invite-card {
    padding: 0.75rem 0.5rem;
  }

  .invite-title {
    display: none;
  }

  .invite-action {
    font-size: var(--text-xs);
  }
}
.chart-wrapper {
  min-width: 300px;
  margin-bottom: 100px;

  & > * {
    margin-top: 1.5rem;
  }

  & > *:first-child {
    margin-top: unset;
  }
}
.chart-header {
  text-align: center;
}

.chart-container {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
  justify-content: center;
  align-items: start;
}

.chart-controls {
  display: flex;
  flex-wrap: wrap;
  flex-direction: row;
  gap: 0.8em;
  justify-content: end;
}

.check-box-wrapper {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  align-items: center;
  gap: 0.25em;
}

.chart-title {
  font-weight: 900;
}

.chart-description {
  margin-left: auto;
  margin-right: auto;
  width: fit-content;
}
</style>
