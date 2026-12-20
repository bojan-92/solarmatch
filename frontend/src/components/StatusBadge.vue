<script setup lang="ts">
defineProps<{ status: string }>()
</script>

<template>
  <mark :class="['badge', status]">{{ status }}</mark>
</template>
