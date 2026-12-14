<script setup lang="ts">
import { ref } from "vue"

const props = defineProps<{ id: string }>()

const copied = ref(false)

function copyLink() {
  const baseHref = window.location.href.split("#")[0]
  navigator.clipboard.writeText(`${baseHref}#${props.id}`)
  copied.value = true
  setTimeout(() => (copied.value = false), 2000)
}
</script>

<template>
  <span class="copy-link">
    <a
      :href="`#${props.id}`"
      aria-label="Copy the link to this section"
      @click="copyLink"
    >
      <font-awesome-icon :icon="['fas', 'link']" />
    </a>
    <span v-if="copied" class="copy-indicator" role="status">
      Copied
      <font-awesome-icon :icon="['fas', 'check']" />
    </span>
  </span>
</template>

<style scoped>
.copy-link {
  white-space: normal;

  & a {
    margin: 0 0.5em;
    font-size: var(--text-xs);
    color: var(--p-neutral-500);

    &:hover,
    &:focus {
      color: var(--color-heading);
    }
  }
}

.copy-indicator {
  font-size: var(--text-sm);
  color: var(--p-neutral-500);
  white-space: nowrap;
}
</style>
