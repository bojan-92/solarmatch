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
  <header class="container">
    <nav>
      <ul>
        <li><strong>SolarMatch</strong></li>
      </ul>
      <ul v-if="auth.user">
        <li v-if="auth.user.role === 'homeowner'">
          <RouterLink to="/projects">My projects</RouterLink>
        </li>
        <template v-else>
          <li><RouterLink to="/browse">Open projects</RouterLink></li>
          <li><RouterLink to="/quotes">My quotes</RouterLink></li>
        </template>
        <li>{{ auth.user.email }}</li>
        <li><button class="secondary outline" @click="logout">Log out</button></li>
      </ul>
    </nav>
  </header>
  <main class="container">
    <RouterView />
  </main>
</template>
