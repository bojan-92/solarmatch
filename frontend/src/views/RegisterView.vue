<script setup lang="ts">
import { reactive, ref, computed } from 'vue'
import { useRouter } from 'vue-router'

import { type ApiError, toApiError } from '@/api/client'
import type { RegisterData } from '@/api/types'
import FieldError from '@/components/FieldError.vue'
import { useAuthStore } from '@/stores/auth'
import { homeFor } from '@/router'

const auth = useAuthStore()
const router = useRouter()

const form = reactive<RegisterData>({
  email: '',
  password: '',
  password_confirm: '',
  first_name: '',
  last_name: '',
  company_name: '',
  role: 'homeowner',
})
const confirmMismatch = computed(
  () => form.password_confirm !== '' && form.password !== form.password_confirm,
)
const error = ref<ApiError | null>(null)
const submitting = ref(false)

async function submit() {
  if (confirmMismatch.value) return
  error.value = null
  submitting.value = true
  try {
    const companyName = form.role === 'installer' ? form.company_name : ''
    await auth.register({ ...form, company_name: companyName })
    if (auth.user) await router.push(homeFor(auth.user.role))
  } catch (e) {
    error.value = toApiError(e)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <article class="form-card">
    <form @submit.prevent="submit">
      <h1>Create an account</h1>

      <fieldset>
        <legend>I am:</legend>
        <label><input v-model="form.role" type="radio" value="homeowner" /> Homeowner</label>
        <label><input v-model="form.role" type="radio" value="installer" /> Installer</label>
      </fieldset>

      <label>
        First name
        <input v-model="form.first_name" autocomplete="given-name" required />
        <FieldError :error="error" field="first_name" />
      </label>
      <label>
        Last name
        <input v-model="form.last_name" autocomplete="family-name" required />
        <FieldError :error="error" field="last_name" />
      </label>
      <label v-if="form.role === 'installer'">
        Company name
        <input v-model="form.company_name" autocomplete="organization" required />
        <FieldError :error="error" field="company_name" />
      </label>
      <label>
        Email
        <input v-model="form.email" type="email" autocomplete="email" required />
        <FieldError :error="error" field="email" />
      </label>
      <label>
        Password
        <input v-model="form.password" type="password" autocomplete="new-password" required />
        <small>At least 8 characters, not only digits.</small>
        <FieldError :error="error" field="password" />
      </label>
      <label>
        Confirm password
        <input
          v-model="form.password_confirm"
          type="password"
          autocomplete="new-password"
          required
          :aria-invalid="confirmMismatch || undefined"
        />
        <small v-if="confirmMismatch" class="error">Passwords do not match.</small>
        <FieldError :error="error" field="password_confirm" />
      </label>

      <p v-if="error" class="error" role="alert">{{ error.message }}</p>
      <button :disabled="submitting || confirmMismatch">Create account</button>
      <p>Already registered? <RouterLink to="/login">Log in</RouterLink></p>
    </form>
  </article>
</template>
