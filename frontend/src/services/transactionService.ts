import { apiClient } from '../api/client'
import type { Transaction } from '../types/transaction'

export const transactionService = {
  getAll: () => apiClient.get<Transaction[]>('/transactions').then((response) => response.data),
  getRecent: (limit = 10) =>
    apiClient
      .get<Transaction[]>('/transactions/recent_transactions', { params: { n_samples: limit } })
      .then((response) => response.data),
  getFraud: () => apiClient.get<Transaction[]>('/transactions/fraud').then((response) => response.data),
  getNonFraud: () => apiClient.get<Transaction[]>('/transactions/not_fraud').then((response) => response.data),
  getById: (transactionId: string) =>
    apiClient.get<Transaction[]>(`/transactions/${encodeURIComponent(transactionId)}`).then((response) => response.data),
}
