import { ref } from 'vue'

import { api } from '@/api/client'
import type { Choices } from '@/api/types'

const choices = ref<Choices | null>(null)
let request: Promise<void> | null = null

export function useChoices() {
  request ??= api<Choices>('GET', '/choices').then((data) => {
    choices.value = data
  })

  function label(kind: keyof Choices, value: string): string {
    return choices.value?.[kind].find((choice) => choice.value === value)?.label ?? value
  }

  return { choices, label }
}
