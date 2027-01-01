import type { RiskLevel } from '../../types/transaction'

export default function RiskBadge({ risk }: { risk: RiskLevel }) {
  const className = risk === 'High Risk' ? 'risk-high' : risk === 'Medium Risk' ? 'risk-medium' : 'risk-low'
  return <span className={`risk-badge ${className}`}>{risk.replace(' Risk', '')}</span>
}
