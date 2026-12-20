<script setup lang="ts">
import { ref, watch } from 'vue'

import { api, toApiError } from '@/api/client'
import type { Page, Project } from '@/api/types'
import StatusBadge from '@/components/StatusBadge.vue'
import { useChoices } from '@/composables/useChoices'
import { money } from '@/utils/format'

const { label } = useChoices()
const pageNumber = ref(1)
const page = ref<Page<Project> | null>(null)
const error = ref('')

async function load() {
  error.value = ''
  try {
    page.value = await api<Page<Project>>('GET', `/projects?page=${pageNumber.value}`)
  } catch (e) {
    error.value = toApiError(e).message
  }
}

watch(pageNumber, load, { immediate: true })
</script>

<template>
  <div class="toolbar">
    <h1>My projects</h1>
    <RouterLink to="/projects/new" role="button">New project</RouterLink>
  </div>

  <p v-if="error" class="error" role="alert">{{ error }}</p>
  <p v-else-if="page && page.count === 0">You have no projects yet.</p>
  <template v-else-if="page">
    <table>
      <thead>
        <tr>
          <th>Address</th>
          <th>Monthly bill</th>
          <th>Roof</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="project in page.results" :key="project.id">
          <td>{{ project.street_address }}, {{ project.zip_code }} {{ project.state }}</td>
          <td>{{ money(project.monthly_bill) }}</td>
          <td>{{ label('roof_types', project.roof_type) }}</td>
          <td><StatusBadge :status="project.status" /></td>
          <td><RouterLink :to="`/projects/${project.id}`">Quotes</RouterLink></td>
        </tr>
      </tbody>
    </table>
    <div class="toolbar">
      <button class="secondary" :disabled="!page.previous" @click="pageNumber--">Previous</button>
      <span>Page {{ pageNumber }}</span>
      <button class="secondary" :disabled="!page.next" @click="pageNumber++">Next</button>
    </div>
  </template>
</template>
