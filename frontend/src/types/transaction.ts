export interface Transaction {
  id: number
  category: string
  amt: number
  gender: string
  state: string
  city_pop: number
  age: number
  hour: number
  day: number
  distance: number
  trans_num: string
  prediction: 'Fraud' | 'Not Fraud' | string
  fraud_probability: number
  created_at: string
}

export type RiskLevel = 'High Risk' | 'Medium Risk' | 'Low Risk'

export function getRiskLevel(probability: number): RiskLevel {
  if (probability >= 0.9) return 'High Risk'
  if (probability >= 0.7) return 'Medium Risk'
  return 'Low Risk'
}
