<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

import { api, toApiError } from '@/api/client'
import type { HomeownerQuote, Project } from '@/api/types'
import StatusBadge from '@/components/StatusBadge.vue'
import { money } from '@/utils/format'

type Sort = 'total_price' | 'price_per_watt' | 'warranty'

const projectId = String(useRoute().params.id)
const project = ref<Project | null>(null)
const quotes = ref<HomeownerQuote[]>([])
const sort = ref<Sort>('total_price')
const loadError = ref('')
const message = ref<{ kind: 'success' | 'error'; text: string } | null>(null)
const accepting = ref<number | null>(null)

async function load() {
  loadError.value = ''
  try {
    const [loadedProject, loadedQuotes] = await Promise.all([
      api<Project>('GET', `/projects/${projectId}`),
      api<HomeownerQuote[]>('GET', `/projects/${projectId}/quotes?sort=${sort.value}`),
    ])
    project.value = loadedProject
    quotes.value = loadedQuotes
  } catch (e) {
    loadError.value = toApiError(e).message
  }
}

watch(sort, load, { immediate: true })

async function accept(quote: HomeownerQuote) {
  const question =
    `Accept the quote from ${quote.installer_company} for ${money(quote.total_price)}? ` +
    'This closes the project and declines every other quote.'
  if (!window.confirm(question)) return

  accepting.value = quote.id
  message.value = null
  try {
    await api('POST', `/quotes/${quote.id}/accept`, { version: quote.version })
    message.value = { kind: 'success', text: `You accepted ${quote.installer_company}'s quote.` }
  } catch (e) {
    message.value = { kind: 'error', text: toApiError(e).message }
  } finally {
    accepting.value = null
    await load()
  }
}
</script>

<template>
  <p v-if="loadError" class="error" role="alert">{{ loadError }}</p>

  <template v-if="project">
    <div class="toolbar">
      <hgroup>
        <h1>{{ project.street_address }}</h1>
        <p>
          {{ project.zip_code }} {{ project.state }} · {{ money(project.monthly_bill) }} per month ·
          <StatusBadge :status="project.status" />
        </p>
      </hgroup>
      <label>
        Sort by
        <select v-model="sort">
          <option value="total_price">Total price</option>
          <option value="price_per_watt">Price per watt</option>
          <option value="warranty">Warranty</option>
        </select>
      </label>
    </div>

    <p v-if="message" :class="message.kind" role="status">{{ message.text }}</p>
    <p v-if="quotes.length === 0">No quotes yet.</p>

    <div v-else class="overflow-auto">
      <table>
        <thead>
          <tr>
            <th>Installer</th>
            <th>System</th>
            <th>Total</th>
            <th>Price / W</th>
            <th>Panels</th>
            <th>Warranty</th>
            <th>Production</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="quote in quotes" :key="quote.id">
            <td>
              {{ quote.installer_company }}
              <br v-if="quote.message" />
              <small v-if="quote.message">{{ quote.message }}</small>
            </td>
            <td>{{ quote.system_size_kw }} kW</td>
            <td>{{ money(quote.total_price) }}</td>
            <td>${{ quote.price_per_watt }}</td>
            <td>{{ quote.panel_count }} × {{ quote.panel_manufacturer }}</td>
            <td>{{ quote.warranty_years }} years</td>
            <td>{{ quote.annual_production_kwh.toLocaleString('en-US') }} kWh/year</td>
            <td><StatusBadge :status="quote.status" /></td>
            <td>
              <button
                v-if="project.status === 'open' && quote.status === 'pending'"
                :disabled="accepting !== null"
                :aria-busy="accepting === quote.id"
                @click="accept(quote)"
              >
                Accept
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </template>
</template>
