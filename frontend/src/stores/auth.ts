import { defineStore } from 'pinia'
import { ref } from 'vue'

import { api } from '@/api/client'
import type { RegisterData, User } from '@/api/types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  let loaded: Promise<void> | null = null

  function load(): Promise<void> {
    loaded ??= api<{ user: User | null }>('GET', '/auth/me').then((data) => {
      user.value = data.user
    })
    return loaded
  }

  async function login(email: string, password: string) {
    user.value = await api<User>('POST', '/auth/login', { email, password })
  }

  async function register(data: RegisterData) {
    user.value = await api<User>('POST', '/auth/register', data)
  }

  async function logout() {
    await api('POST', '/auth/logout')
    user.value = null
  }

  return { user, load, login, register, logout }
})
