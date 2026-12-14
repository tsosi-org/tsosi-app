<script setup lang="ts">
import AccordionContent from "primevue/accordioncontent"
import AccordionHeader from "primevue/accordionheader"
import AccordionPanel from "primevue/accordionpanel"

import CopyLinkAtom from "@/components/atoms/CopyLinkAtom.vue"

const props = defineProps<{ id: string }>()
</script>

<template>
  <AccordionPanel :id="props.id" :value="props.id" class="linked-panel">
    <AccordionHeader>
      <span class="panel-title as-heading"><slot name="title" /></span>
    </AccordionHeader>
    <CopyLinkAtom :id="props.id" class="panel-link" />
    <AccordionContent>
      <slot />
    </AccordionContent>
  </AccordionPanel>
</template>

<style scoped>
.linked-panel {
  position: relative;
}

.panel-title {
  padding-right: 2.5rem;
  text-align: left;
  font-size: var(--text-md);
  color: var(--color-heading);
}

.panel-link {
  position: absolute;
  top: 1.125rem;
  right: 2.75rem;
  display: flex;
  flex-direction: row-reverse;
  align-items: center;
  height: calc(var(--text-md) * 1.6);
  background: var(--p-accordion-header-background);

  & :deep(a) {
    display: flex;
  }
}
</style>
