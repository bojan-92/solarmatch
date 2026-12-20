<script setup lang="ts">
import { useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

async function logout() {
  await auth.logout()
  await router.push('/login')
}
</script>

<template>
  <header>
    <strong>SolarMatch</strong>
    <nav v-if="auth.user">
      <RouterLink v-if="auth.user.role === 'homeowner'" to="/projects">My projects</RouterLink>
      <RouterLink v-else to="/browse">Open projects</RouterLink>
      <span>{{ auth.user.email }}</span>
      <button @click="logout">Log out</button>
    </nav>
  </header>
  <main>
    <RouterView />
  </main>
</template>
