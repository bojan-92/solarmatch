const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

export function money(value: string): string {
  return usd.format(Number(value))
}
