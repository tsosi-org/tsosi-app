<script setup lang="ts">
import { computed } from "vue"

import { type EntityDetails } from "@/singletons/ref-data"

// Short text at the top of each data tab of an entity page, with the limits
// of the data shown
const props = defineProps<{
  entity: EntityDetails
}>()

const isDoajOrDoab = computed(() =>
  props.entity.identifiers.some(
    (id) =>
      (id.registry == "ror" && id.value == "05amyt365") ||
      (id.registry == "_custom" && id.value == "doab_oapen"),
  ),
)
</script>

<template>
  <div class="tab-intro">
    <div class="tab-intro__text">
      <p class="intro"><slot /></p>
      <p v-if="isDoajOrDoab" class="note">
        DOAJ and DOAB data only start from 2021:
        <RouterLink to="/pages/faq#doaj-or-doab-page-missing-institution"
          >see the FAQ</RouterLink
        >.
      </p>
    </div>
  </div>
</template>

<style scoped>
.tab-intro {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5em 1em;
  margin-bottom: 1.5em;
  color: var(--p-tabs-tab-hover-color);
}

.tab-intro p {
  margin: 0;
}

.tab-intro p + p {
  margin-top: 0.4em;
}

.intro {
  font-size: var(--text-base);
}

.note {
  font-size: var(--text-sm);
  font-style: italic;
}

.note a {
  text-decoration: underline;
}
</style>
