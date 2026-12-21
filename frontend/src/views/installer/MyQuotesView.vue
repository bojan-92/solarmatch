<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { api, toApiError } from '@/api/client'
import type { InstallerQuote, Page } from '@/api/types'
import StatusBadge from '@/components/StatusBadge.vue'
import { money } from '@/utils/format'

const pageNumber = ref(1)
const page = ref<Page<InstallerQuote> | null>(null)
const loadError = ref('')
const message = ref<{ kind: 'success' | 'error'; text: string } | null>(null)
const withdrawing = ref<number | null>(null)

async function load(number = pageNumber.value) {
  loadError.value = ''
  pageNumber.value = number
  try {
    page.value = await api<Page<InstallerQuote>>('GET', `/quotes?page=${number}`)
  } catch (e) {
    loadError.value = toApiError(e).message
  }
}

onMounted(() => load(1))

async function withdraw(quote: InstallerQuote) {
  if (!window.confirm('Withdraw this quote? The homeowner will no longer see it.')) return

  withdrawing.value = quote.id
  message.value = null
  try {
    await api('POST', `/quotes/${quote.id}/withdraw`)
    message.value = { kind: 'success', text: 'Quote withdrawn.' }
  } catch (e) {
    message.value = { kind: 'error', text: toApiError(e).message }
  } finally {
    withdrawing.value = null
    await load()
  }
}
</script>

<template>
  <div class="toolbar">
    <h1>My quotes</h1>
    <RouterLink to="/browse">Browse open projects</RouterLink>
  </div>

  <p v-if="message" :class="message.kind" role="status">{{ message.text }}</p>
  <p v-if="loadError" class="error" role="alert">{{ loadError }}</p>
  <p v-else-if="page && page.count === 0">You have not sent any quotes yet.</p>
  <template v-else-if="page">
    <div class="overflow-auto">
      <table>
        <thead>
          <tr>
            <th>Project</th>
            <th>System</th>
            <th>Total</th>
            <th>Price / W</th>
            <th>Warranty</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="quote in page.results" :key="quote.id">
            <td>
              <RouterLink :to="`/browse/${quote.project.id}`">
                {{ quote.project.zip_code }} {{ quote.project.state }}
              </RouterLink>
              <br v-if="quote.project.street_address" />
              <small v-if="quote.project.street_address">{{ quote.project.street_address }}</small>
            </td>
            <td>{{ quote.system_size_kw }} kW</td>
            <td>{{ money(quote.total_price) }}</td>
            <td>${{ quote.price_per_watt }}</td>
            <td>{{ quote.warranty_years }} years</td>
            <td><StatusBadge :status="quote.status" /></td>
            <td>
              <template v-if="quote.status === 'pending'">
                <RouterLink :to="`/quotes/${quote.id}/edit`">Edit</RouterLink>
                ·
                <a
                  href="#"
                  :aria-busy="withdrawing === quote.id"
                  @click.prevent="withdrawing === null && withdraw(quote)"
                >
                  Withdraw
                </a>
              </template>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="toolbar">
      <button class="secondary" :disabled="!page.previous" @click="load(pageNumber - 1)">
        Previous
      </button>
      <span>Page {{ pageNumber }}</span>
      <button class="secondary" :disabled="!page.next" @click="load(pageNumber + 1)">Next</button>
    </div>
  </template>
</template>
