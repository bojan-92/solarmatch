<script setup lang="ts">
import { reactive } from 'vue'

import type { ApiError } from '@/api/client'
import type { QuoteFields, QuoteFormValues } from '@/api/types'
import FieldError from '@/components/FieldError.vue'

const props = defineProps<{
  initial?: QuoteFields
  submitLabel: string
  submitting: boolean
  error: ApiError | null
}>()
const emit = defineEmits<{ submit: [values: QuoteFormValues] }>()

const start = props.initial
const form = reactive<QuoteFormValues>({
  system_size_kw: start?.system_size_kw ?? '',
  total_price: start?.total_price ?? '',
  panel_manufacturer: start?.panel_manufacturer ?? '',
  panel_count: start?.panel_count ?? '',
  warranty_years: start?.warranty_years ?? '',
  annual_production_kwh: start?.annual_production_kwh ?? '',
  message: start?.message ?? '',
})
</script>

<template>
  <form @submit.prevent="emit('submit', { ...form })">
    <div class="grid">
      <label>
        System size (kW)
        <input v-model="form.system_size_kw" inputmode="decimal" placeholder="7.50" required />
        <FieldError :error="error" field="system_size_kw" />
      </label>
      <label>
        Total price (USD)
        <input v-model="form.total_price" inputmode="decimal" placeholder="21000.00" required />
        <FieldError :error="error" field="total_price" />
      </label>
    </div>
    <div class="grid">
      <label>
        Panel manufacturer
        <input v-model="form.panel_manufacturer" required />
        <FieldError :error="error" field="panel_manufacturer" />
      </label>
      <label>
        Number of panels
        <input v-model="form.panel_count" type="number" min="1" required />
        <FieldError :error="error" field="panel_count" />
      </label>
    </div>
    <div class="grid">
      <label>
        Warranty (years)
        <input v-model="form.warranty_years" type="number" min="1" required />
        <FieldError :error="error" field="warranty_years" />
      </label>
      <label>
        Annual production (kWh)
        <input v-model="form.annual_production_kwh" type="number" min="1" required />
        <FieldError :error="error" field="annual_production_kwh" />
      </label>
    </div>
    <label>
      Message (optional)
      <textarea v-model="form.message" rows="3" maxlength="2000"></textarea>
      <FieldError :error="error" field="message" />
    </label>

    <p v-if="error" class="error" role="alert">{{ error.message }}</p>
    <button :disabled="submitting" :aria-busy="submitting">{{ submitLabel }}</button>
  </form>
</template>
