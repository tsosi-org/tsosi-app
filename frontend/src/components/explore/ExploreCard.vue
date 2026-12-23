<script setup lang="ts">
import { ref, watch, type DeepReadonly } from "vue"

import ProviderCorner from "@/components/atoms/ProviderCornerAtom.vue"
import type { Entity } from "@/singletons/ref-data"
import { getEntityUrl } from "@/utils/url-utils"

/**
 * A square card of the Explore page: the logo of the organization, its name
 * on hover or in place of a missing logo.
 */
const props = defineProps<{ entity: DeepReadonly<Entity> }>()

// A logo that fails to load gives way to the name
const logoFailed = ref(false)
watch(
  () => props.entity.logo,
  () => {
    logoFailed.value = false
  },
)
</script>

<template>
  <RouterLink
    :to="getEntityUrl(props.entity as Entity)"
    class="explore-card"
    :aria-label="props.entity.name"
  >
    <ProviderCorner v-if="props.entity.is_partner" />
    <span class="logo-box" v-tooltip.top="props.entity.name">
      <img
        v-if="props.entity.logo && !logoFailed"
        :src="props.entity.logo"
        alt=""
        loading="lazy"
        @error="logoFailed = true"
      />
      <span v-else class="name-fallback">{{
        props.entity.short_name || props.entity.name
      }}</span>
    </span>
  </RouterLink>
</template>

<style scoped>
.explore-card {
  position: relative;
  display: flex;
  flex-direction: column;
  aspect-ratio: 1;
  padding: 14px;
  border: var(--card-border);
  border-radius: var(--card-radius);
  background: var(--color-background);
  overflow: hidden;
  color: inherit;
  text-decoration: none;
  transition: border-color 0.2s ease;
}

.explore-card:hover {
  border-color: var(--card-border-color-hover);
}

.logo-box {
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-box img {
  max-width: 80%;
  max-height: 64px;
  object-fit: contain;
}

.name-fallback {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  font-family: Mount;
  font-weight: 700;
  font-size: var(--text-md);
  line-height: 1.3;
  text-align: center;
  color: var(--p-primary-800);
}

@media screen and (max-width: 700px) {
  .explore-card {
    padding: 10px;
  }

  .logo-box img {
    max-height: 56px;
  }

  .name-fallback {
    font-size: var(--text-sm);
  }
}
</style>
