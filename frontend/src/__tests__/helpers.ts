export type FetchLike = (url: string, init?: RequestInit) => Promise<Response>
export function fakeResponse(status: number, body: unknown, { json = true } = {}): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => (json ? Promise.resolve(body) : Promise.reject(new SyntaxError('Not JSON'))),
  } as unknown as Response
}
