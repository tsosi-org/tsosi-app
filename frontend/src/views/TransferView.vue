<script setup lang="ts">
import Divider from "primevue/divider"
import { onBeforeMount, ref, type Ref } from "vue"
import { useRoute } from "vue-router"

import Loader from "@/components/atoms/LoaderAtom.vue"
import NotFound from "@/components/atoms/NotFound.vue"
import Breadcrumb, {
  type BreadcrumbItem,
} from "@/components/BreadcrumbComponent.vue"
import Summary from "@/components/SummaryComponent.vue"
import { isDesktop } from "@/composables/useMediaQuery"
import {
  getTransferDetails,
  type Entity,
  type TransferDetails,
} from "@/singletons/ref-data"
import { type DataFieldProps } from "@/utils/data-utils"
import { getEntityBaseUrl, getEntityUrl } from "@/utils/url-utils"

const route = useRoute()
const transfer: Ref<TransferDetails | null> = ref(null)
const loading = ref(true)

const breadcrumb: Ref<Array<BreadcrumbItem> | null> = ref(null)

onBeforeMount(async () => {
  const result = await getTransferDetails(route.params.id as string)
  if (result == null) {
    loading.value = false
    return
  }
  transfer.value = result

  const recipient = transfer.value.recipient as Entity | undefined
  breadcrumb.value = [
    {
      label: "Home",
      route: "/",
      icon: ["fas", "house"],
    },
    // Missing if the API didn't return it
    ...(recipient
      ? [
          {
            label: recipient.name,
            route: getEntityUrl(recipient),
            icon: ["fas", "building-columns"],
          } as BreadcrumbItem,
        ]
      : []),
    {
      label: transfer.value.id,
      route: route.path,
      icon: ["fas", "magnifying-glass-chart"],
    },
  ]

  loading.value = false
})

const dataConfig: Array<DataFieldProps> = [
  {
    id: "id",
    title: "ID",
    field: "id",
    type: "string",
  },
  {
    id: "emitter",
    title: "Emitter",
    field: "emitter",
    type: "entityLink",
    fieldLink: {
      base: getEntityBaseUrl(),
      suffix: "emitter.id",
      suffixType: "field",
    },
  },
  {
    id: "emitterCountry",
    title: "Country",
    field: "emitter.country",
    type: "country",
  },
  {
    id: "recipient",
    title: "Recipient",
    field: "recipient",
    type: "entityLink",
    fieldLabel: "recipient.name",
    fieldLink: {
      base: getEntityBaseUrl(),
      suffix: "recipient.id",
      suffixType: "field",
    },
  },
  {
    id: "agents",
    title: "Intermediary",
    field: "agents",
    type: "entityLink",
    fieldLabel: "agent.name",
    fieldLink: {
      base: getEntityBaseUrl(),
      suffix: "agent.id",
      suffixType: "field",
    },
  },
  {
    id: "amount",
    title: "Amount",
    field: "amount",
    type: "number",
  },
  {
    id: "currency",
    title: "Currency",
    field: "currency",
    type: "string",
  },
  {
    id: "dateClc",
    title: "Date computed",
    field: "date_clc",
    type: "dateWithPrecision",
  },
  {
    id: "dateAgreement",
    title: "Date agreement",
    field: "date_agreement",
    type: "dateWithPrecision",
  },
  {
    id: "dateInvoice",
    title: "Date invoice",
    field: "date_invoice",
    type: "dateWithPrecision",
  },
  {
    id: "datePaymentRecipient",
    title: "Date payment received",
    field: "date_payment_recipient",
    type: "dateWithPrecision",
  },
  {
    id: "datePaymentEmitter",
    title: "Date payment emitted",
    field: "date_payment_emitter",
    type: "dateWithPrecision",
  },
  {
    id: "dateStart",
    title: "Date start",
    field: "date_start",
    type: "dateWithPrecision",
  },
  {
    id: "dateEnd",
    title: "Date end",
    field: "date_end",
    type: "dateWithPrecision",
  },
]

const metadataConfig: Array<DataFieldProps> = [
  {
    id: "sources",
    title: "Sources",
    field: "sources",
    tsosiIcon: true,
    type: "entityLink",
    fieldLabel: "source.name",
    fieldLink: {
      base: getEntityBaseUrl(),
      suffix: "source.id",
      suffixType: "field",
    },
    info: "TSOSI data providers that have declared this transfer",
  },
]
</script>

<template>
  <Loader v-if="loading" width="150px"></Loader>
  <NotFound v-else-if="!transfer"></NotFound>
  <div v-else class="container">
    <div class="regular-content">
      <Breadcrumb v-if="breadcrumb" :items="breadcrumb" />
      <h1 style="margin: 1.5rem 0.5rem">Transfer details</h1>
      <div class="data-layout" :class="{ desktop: isDesktop }">
        <div class="data-content">
          <h2 class="summary-title">Data</h2>
          <Summary :data="transfer" :fields="dataConfig" :explicit="true" />
        </div>
        <Divider :layout="isDesktop ? 'vertical' : 'horizontal'" />
        <div>
          <h2 class="summary-title">Metadata</h2>
          <Summary :data="transfer" :fields="metadataConfig" :explicit="true" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.data-layout.desktop {
  display: flex;
}

.data-content {
  flex: 0 0 50%;
}

.data-content:deep(a) {
  text-decoration: underline;
}

.summary-title {
  margin-top: 0.5rem;
  margin-bottom: 0.5rem;
  margin-left: min(10%, 50px);
  text-decoration: underline;
}
</style>
