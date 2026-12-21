import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'

import { type FetchLike, fakeResponse } from '@/__tests__/helpers'
import ProjectQuotesView from '@/views/homeowner/ProjectQuotesView.vue'

vi.mock('vue-router', () => ({ useRoute: () => ({ params: { id: '5' } }) }))

const project = {
  id: 5,
  street_address: '12 Oak Street',
  zip_code: '94105',
  state: 'CA',
  monthly_bill: '180.00',
  roof_type: 'metal',
  note: '',
  status: 'open',
  created_at: '2026-12-20T10:00:00Z',
}

const quote = {
  id: 12,
  installer_company: 'Sunny Solar',
  system_size_kw: '7.50',
  total_price: '21000.00',
  price_per_watt: '2.80',
  panel_manufacturer: 'REC',
  panel_count: 19,
  warranty_years: 25,
  annual_production_kwh: 10500,
  message: '',
  status: 'pending',
  version: 3,
  created_at: '2026-12-20T11:00:00Z',
}

afterEach(() => vi.unstubAllGlobals())

it('accepts the version the homeowner saw and reloads when the quote has changed', async () => {
  vi.stubGlobal('confirm', () => true)
  const fetchMock = vi.fn<FetchLike>((url, init) => {
    if (init?.method === 'POST') {
      return Promise.resolve(
        fakeResponse(409, { detail: 'This quote has changed since you loaded it.' }),
      )
    }
    if (url.includes('/quotes')) return Promise.resolve(fakeResponse(200, [quote]))
    return Promise.resolve(fakeResponse(200, project))
  })
  vi.stubGlobal('fetch', fetchMock)

  const wrapper = mount(ProjectQuotesView)
  await flushPromises()
  const acceptButton = wrapper.findAll('button').find((button) => button.text() === 'Accept')
  await acceptButton!.trigger('click')
  await flushPromises()

  const acceptCall = fetchMock.mock.calls.find(([, init]) => init?.method === 'POST')
  expect(acceptCall?.[0]).toBe('/api/quotes/12/accept')
  expect(JSON.parse(String(acceptCall?.[1]?.body))).toEqual({ version: 3 })
  expect(wrapper.text()).toContain('This quote has changed since you loaded it.')
  const quoteLoads = fetchMock.mock.calls.filter(([url]) => url.includes('/quotes?sort='))
  expect(quoteLoads).toHaveLength(2)
})
