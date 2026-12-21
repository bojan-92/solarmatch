<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { type ApiError, api, toApiError } from '@/api/client'
import type { Project, QuoteFormValues } from '@/api/types'
import QuoteForm from '@/components/QuoteForm.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import { useChoices } from '@/composables/useChoices'
import { money } from '@/utils/format'

const projectId = String(useRoute().params.id)
const router = useRouter()
const { label } = useChoices()

const project = ref<Project | null>(null)
const loadError = ref('')
const error = ref<ApiError | null>(null)
const submitting = ref(false)

onMounted(async () => {
  try {
    project.value = await api<Project>('GET', `/projects/${projectId}`)
  } catch (e) {
    loadError.value = toApiError(e).message
  }
})

async function submit(values: QuoteFormValues) {
  error.value = null
  submitting.value = true
  try {
    await api('POST', `/projects/${projectId}/quotes`, values)
    await router.push('/quotes')
  } catch (e) {
    error.value = toApiError(e)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <p v-if="loadError" class="error" role="alert">{{ loadError }}</p>

  <template v-if="project">
    <hgroup>
      <h1>{{ project.zip_code }} {{ label('states', project.state) }}</h1>
      <p>
        {{ money(project.monthly_bill) }} per month ·
        {{ label('roof_types', project.roof_type) }} roof · <StatusBadge :status="project.status" />
      </p>
    </hgroup>

    <p v-if="project.street_address"><strong>Address:</strong> {{ project.street_address }}</p>
    <p v-else><small>The street address is shown once your quote is accepted.</small></p>
    <blockquote v-if="project.note">{{ project.note }}</blockquote>

    <article v-if="project.status === 'open'" class="form-card">
      <h2>Submit a quote</h2>
      <QuoteForm
        submit-label="Submit quote"
        :submitting="submitting"
        :error="error"
        @submit="submit"
      />
    </article>
    <p v-else>This project is closed and no longer takes quotes.</p>
  </template>
</template>
