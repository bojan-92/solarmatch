import { afterEach, describe, expect, it, vi } from 'vitest'
import { type FetchLike, fakeResponse } from '@/__tests__/helpers'
import { ApiError, api } from '@/api/client.ts'

afterEach(() => {
  vi.unstubAllGlobals()
  document.cookie = 'csrftoken=; max-age=0'
})

async function errorOf(request: Promise<unknown>): Promise<ApiError> {
  try {
    await request
  } catch (e) {
    if (e instanceof ApiError) return e
    throw e
  }
  throw new Error('Expected the request to fail')
}

describe('api', () => {
  it('sends the CSRF cookie as a header on writes, but not on reads', async () => {
    document.cookie = 'csrftoken=token-from-django'
    const fetchMock = vi.fn<FetchLike>().mockResolvedValue(fakeResponse(200, {}))
    vi.stubGlobal('fetch', fetchMock)

    await api('GET', '/projects')
    await api('POST', '/projects', { zip_code: '94105' })

    const readInit = fetchMock.mock.calls[0]?.[1]
    const writeInit = fetchMock.mock.calls[1]?.[1]
    const readHeaders = readInit?.headers as Record<string, string>
    const writeHeaders = writeInit?.headers as Record<string, string>
    expect(readHeaders['X-CSRFToken']).toBeUndefined()
    expect(readInit?.body).toBeUndefined()
    expect(writeHeaders['X-CSRFToken']).toBe('token-from-django')
    expect(writeInit?.body).toBe('{"zip_code":"94105"}')
  })

  it('turns DRF field errors and non-JSON error pages into readable errors', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn<FetchLike>()
        .mockResolvedValueOnce(
          fakeResponse(400, {
            total_price: ['Ensure this value is greater than or equal to 0.01.'],
          }),
        )
        .mockResolvedValueOnce(fakeResponse(403, null, { json: false })),
    )

    const fieldError = await errorOf(api('POST', '/projects/1/quotes', {}))
    const pageError = await errorOf(api('POST', '/auth/login', {}))

    expect(fieldError.fieldError('total_price')).toBe(
      'Ensure this value is greater than or equal to 0.01.',
    )
    expect(pageError.message).toBe('Request failed (403).')
  })
})
