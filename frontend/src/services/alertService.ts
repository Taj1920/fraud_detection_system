import { apiClient } from '../api/client'
import type { Transaction } from '../types/transaction'

export interface AlertStats {
  transactions_today: { value: number; change: number }
  flagged_transactions: { value: number; change: number }
  high_risk: { value: number; change: number }
  total_amount: { value: number; change: number }
}

export const alertService = {
  getAll: () => apiClient.get<Transaction[]>('/alerts').then((response) => response.data),
  getHigh: () => apiClient.get<Transaction[]>('/alerts/high').then((response) => response.data),
  getMedium: () => apiClient.get<Transaction[]>('/alerts/medium').then((response) => response.data),
  getStats: () => apiClient.get<AlertStats>('/alerts/stats').then((response) => response.data),
}
