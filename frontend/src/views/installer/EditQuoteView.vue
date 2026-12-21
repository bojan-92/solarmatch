<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { type ApiError, api, toApiError } from '@/api/client'
import type { InstallerQuote, QuoteFormValues } from '@/api/types'
import QuoteForm from '@/components/QuoteForm.vue'
import StatusBadge from '@/components/StatusBadge.vue'

const quoteId = String(useRoute().params.id)
const router = useRouter()

const quote = ref<InstallerQuote | null>(null)
const loadError = ref('')
const error = ref<ApiError | null>(null)
const submitting = ref(false)

async function load() {
  try {
    quote.value = await api<InstallerQuote>('GET', `/quotes/${quoteId}`)
  } catch (e) {
    loadError.value = toApiError(e).message
  }
}

onMounted(load)

async function submit(values: QuoteFormValues) {
  if (!quote.value) return
  error.value = null
  submitting.value = true
  try {
    await api('PUT', `/quotes/${quoteId}`, { ...values, version: quote.value.version })
    await router.push('/quotes')
  } catch (e) {
    error.value = toApiError(e)
    if (error.value.status === 409) await load()
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <p v-if="loadError" class="error" role="alert">{{ loadError }}</p>

  <article v-if="quote" class="form-card">
    <h1>Edit quote</h1>
    <p>
      Project {{ quote.project.zip_code }} {{ quote.project.state }} ·
      <StatusBadge :status="quote.status" />
    </p>
    <QuoteForm
      v-if="quote.status === 'pending'"
      :key="quote.version"
      :initial="quote"
      submit-label="Save changes"
      :submitting="submitting"
      :error="error"
      @submit="submit"
    />
    <template v-else>
      <p v-if="error" class="error" role="alert">{{ error.message }}</p>
      <p>Only pending quotes can be changed.</p>
    </template>
  </article>
</template>
