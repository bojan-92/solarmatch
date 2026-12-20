<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { type ApiError, api, toApiError } from '@/api/client'
import type { Project, ProjectInput } from '@/api/types'
import FieldError from '@/components/FieldError.vue'
import { useChoices } from '@/composables/useChoices'

const router = useRouter()
const { choices } = useChoices()

const form = reactive<ProjectInput>({
  street_address: '',
  zip_code: '',
  state: '',
  monthly_bill: '',
  roof_type: '',
  note: '',
})
const error = ref<ApiError | null>(null)
const submitting = ref(false)

async function submit() {
  error.value = null
  submitting.value = true
  try {
    const project = await api<Project>('POST', '/projects', form)
    await router.push(`/projects/${project.id}`)
  } catch (e) {
    error.value = toApiError(e)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <article class="form-card">
    <h1>New project</h1>
    <form @submit.prevent="submit">
      <label>
        Street address
        <input v-model="form.street_address" autocomplete="street-address" required />
        <small>Installers see only your ZIP code and state until you accept their quote.</small>
        <FieldError :error="error" field="street_address" />
      </label>
      <label>
        ZIP code
        <input v-model="form.zip_code" inputmode="numeric" maxlength="5" required />
        <FieldError :error="error" field="zip_code" />
      </label>
      <label>
        State
        <select v-model="form.state" required>
          <option value="" disabled>Choose a state</option>
          <option v-for="state in choices?.states" :key="state.value" :value="state.value">
            {{ state.label }}
          </option>
        </select>
        <FieldError :error="error" field="state" />
      </label>
      <label>
        Average monthly electric bill (USD)
        <input v-model="form.monthly_bill" inputmode="decimal" placeholder="150.00" required />
        <FieldError :error="error" field="monthly_bill" />
      </label>
      <label>
        Roof type
        <select v-model="form.roof_type" required>
          <option value="" disabled>Choose a roof type</option>
          <option v-for="roof in choices?.roof_types" :key="roof.value" :value="roof.value">
            {{ roof.label }}
          </option>
        </select>
        <FieldError :error="error" field="roof_type" />
      </label>
      <label>
        Note (optional)
        <textarea v-model="form.note" rows="3" maxlength="2000"></textarea>
        <small>Installers can read this. Do not include your address.</small>
        <FieldError :error="error" field="note" />
      </label>

      <p v-if="error" class="error" role="alert">{{ error.message }}</p>
      <button :disabled="submitting" :aria-busy="submitting">Create project</button>
    </form>
  </article>
</template>
