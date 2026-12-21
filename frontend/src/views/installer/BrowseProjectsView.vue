<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'

import { api, toApiError } from '@/api/client'
import type { Page, Project } from '@/api/types'
import { useChoices } from '@/composables/useChoices'
import { money } from '@/utils/format'

const { choices, label } = useChoices()
const state = ref('')
const pageNumber = ref(1)
const page = ref<Page<Project> | null>(null)
const error = ref('')

async function load(number: number) {
  error.value = ''
  pageNumber.value = number
  const params = new URLSearchParams({ page: String(number) })
  if (state.value) params.set('state', state.value)
  try {
    page.value = await api<Page<Project>>('GET', `/projects?${params}`)
  } catch (e) {
    error.value = toApiError(e).message
  }
}

onMounted(() => load(1))
watch(state, () => load(1))
</script>

<template>
  <div class="toolbar">
    <h1>Open projects</h1>
    <label>
      State
      <select v-model="state">
        <option value="">All states</option>
        <option v-for="option in choices?.states" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>
    </label>
  </div>

  <p v-if="error" class="error" role="alert">{{ error }}</p>
  <p v-else-if="page && page.count === 0">No open projects here right now.</p>
  <template v-else-if="page">
    <table>
      <thead>
        <tr>
          <th>Location</th>
          <th>Monthly bill</th>
          <th>Roof</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="project in page.results" :key="project.id">
          <td>{{ project.zip_code }} {{ label('states', project.state) }}</td>
          <td>{{ money(project.monthly_bill) }}</td>
          <td>{{ label('roof_types', project.roof_type) }}</td>
          <td><RouterLink :to="`/browse/${project.id}`">View and quote</RouterLink></td>
        </tr>
      </tbody>
    </table>
    <div class="toolbar">
      <button class="secondary" :disabled="!page.previous" @click="load(pageNumber - 1)">
        Previous
      </button>
      <span>Page {{ pageNumber }}</span>
      <button class="secondary" :disabled="!page.next" @click="load(pageNumber + 1)">Next</button>
    </div>
  </template>
</template>
