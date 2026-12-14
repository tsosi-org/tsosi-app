<script setup lang="ts">
import CopyLinkAtom from "@/components/atoms/CopyLinkAtom.vue"

interface StaticSectionProps {
  id?: string
  titleTag?: "h1" | "h2"
  titleClasses?: string[]
  noLink?: boolean
  title: string
  content?: string
}

const props = defineProps<StaticSectionProps>()
</script>

<template>
  <div class="static-section" :id="props.id">
    <div class="section-header">
      <h2
        v-if="!props.titleTag || props.titleTag == 'h2'"
        class="section-title"
      >
        <slot name="title">
          {{ props.title.split(" ").slice(0, -1).join(" ") + " " }}
        </slot>
        <span style="white-space: nowrap">
          <template v-if="!$slots.title">
            {{ props.title.split(" ").slice(-1)[0] }}
          </template>
          <CopyLinkAtom v-if="props.id && !props.noLink" :id="props.id" />
        </span>
      </h2>
      <h1 v-else class="section-title">
        <slot name="title">{{ props.title }}</slot>
        <CopyLinkAtom v-if="props.id && !props.noLink" :id="props.id" />
      </h1>
    </div>

    <div>
      <slot>
        {{ props.content }}
      </slot>
    </div>
  </div>
</template>

<style scoped>
.static-section.targeted {
  & .section-header {
    background-color: var(--p-primary-50) !important;
    border-bottom-left-radius: 0;
    border-bottom-right-radius: 0;
    padding-left: 5px;
  }
}

.static-section .static-section h2 {
  margin: 0.35em 0;
  margin-left: 20px;
  font-size: var(--text-base);
}
</style>
