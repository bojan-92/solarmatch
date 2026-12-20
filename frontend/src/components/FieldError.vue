<script setup lang="ts">
import type { ApiError } from '@/api/client'

defineProps<{ error: ApiError | null; field: string }>()
</script>

<template>
  <small v-if="error?.fieldError(field)" class="error">{{ error.fieldError(field) }}</small>
</template>
