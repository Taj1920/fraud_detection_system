import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { Bell, Search } from 'lucide-react'
import { alertService } from '../services/alertService'
import { getRiskLevel } from '../types/transaction'
import RiskBadge from '../components/common/RiskBadge'
import { useDashboardRefresh } from '../hooks/useDashboardRefresh'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateViews'

function formatMoney(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

export default function AlertsPage() {
  const navigate = useNavigate()
  const [search, setSearch] = useState('')
  const [severity, setSeverity] = useState('All')
  const refreshInterval = useDashboardRefresh()
  const alerts = useQuery({ queryKey: ['alerts'], queryFn: alertService.getAll, refetchInterval: refreshInterval })

  const filtered = useMemo(() => (alerts.data ?? []).filter((alert) => {
    const matchesSearch = !search.trim() || alert.trans_num.toLowerCase().includes(search.trim().toLowerCase())
    const matchesSeverity = severity === 'All' || getRiskLevel(alert.fraud_probability) === severity
    return matchesSearch && matchesSeverity
  }), [alerts.data, search, severity])

  return (
    <div className="alerts-page">
      <section className="filters-card compact">
        <label className="search-field">
          <Search size={17} />
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search alert by transaction ID" />
        </label>
        <label className="filter-field">
          <span>Severity</span>
          <select value={severity} onChange={(event) => setSeverity(event.target.value)}>
            <option>All</option><option>High Risk</option><option>Medium Risk</option><option>Low Risk</option>
          </select>
        </label>
      </section>

      <section className="panel alerts-panel">
        <div className="panel-header">
          <div><h2>Suspicious Transactions</h2><span>{filtered.length} alert(s)</span></div>
          <Bell size={18} />
        </div>
        {alerts.isLoading ? <LoadingState /> : alerts.isError ? <ErrorState /> : (
          filtered.length ? (
            <div className="table-wrap">
              <table>
                <thead><tr><th>Transaction ID</th><th>Amount</th><th>Fraud Probability</th><th>Severity</th><th>Alert Creation</th><th>Action</th></tr></thead>
                <tbody>
                  {filtered.map((alert) => (
                    <tr key={alert.id}>
                      <td className="mono">{alert.trans_num}</td>
                      <td>{formatMoney(alert.amt)}</td>
                      <td>{(alert.fraud_probability * 100).toFixed(1)}%</td>
                      <td><RiskBadge risk={getRiskLevel(alert.fraud_probability)} /></td>
                      <td>{new Date(alert.created_at).toLocaleString()}</td>
                      <td>
                        <button className="row-action" onClick={() => navigate(`/transactions?transaction=${encodeURIComponent(alert.trans_num)}`)}>View Details</button>
                        <button className="row-action secondary" onClick={() => navigate(`/investigations?transaction=${encodeURIComponent(alert.trans_num)}`)}>Investigate</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : <EmptyState message="No alerts match the current filters." />
        )}
      </section>
    </div>
  )
}
