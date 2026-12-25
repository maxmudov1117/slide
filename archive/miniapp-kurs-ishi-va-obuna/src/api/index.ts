import { testApi } from './test'
import type { Api } from './types'

// The Django client takes this place once the server exists; screens do not change.
export const api: Api = testApi
export * from './types'
