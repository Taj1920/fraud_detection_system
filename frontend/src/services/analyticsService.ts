import { apiClient } from '../api/client'
import type { Transaction } from '../types/transaction'

export interface SummaryMetric {
  value: number
  change: number
}

export interface Summary {
  time_range: string
  total_transactions: SummaryMetric
  fraud_transactions: SummaryMetric
  fraud_rate: SummaryMetric
  total_amount: SummaryMetric
}

export const analyticsService = {
  getSummary: (days = 7) =>
    apiClient.get<Summary>('/analytics/summary', { params: { days } }).then((response) => response.data),
  getMonthTrends: () =>
    apiClient.get<Record<string, number>>('/analytics/month-wise-trends').then((response) => response.data),
  getStateTrends: () =>
    apiClient.get<Record<string, number>>('/analytics/state-wise').then((response) => response.data),
  getCategoryFraud: () =>
    apiClient.get<Record<string, number>>('/analytics/category-wise-fraud').then((response) => response.data),
  getHourlyTransactions: () =>
    apiClient.get<Record<string, number>>('/analytics/hourly-transaction').then((response) => response.data),
  getFraudTransactions: () =>
    apiClient.get<Transaction[]>('/transactions/fraud').then((response) => response.data),
}
