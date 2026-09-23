// The free-tier backend sleeps when idle and takes up to a minute to wake, so
// the first requests of a visit can fail transiently -- retry instead of
// giving up on the first error.
export async function withRetry<T>(fn: () => Promise<T>, attempts = 25, delayMs = 3000): Promise<T> {
  let lastError: unknown
  for (let i = 0; i < attempts; i++) {
    try {
      return await fn()
    } catch (err) {
      lastError = err
      if (i < attempts - 1) await new Promise((resolve) => setTimeout(resolve, delayMs))
    }
  }
  throw lastError
}
