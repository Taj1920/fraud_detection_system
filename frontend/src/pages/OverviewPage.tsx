import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  AlertTriangle,
  ArrowRight,
  CreditCard,
  DollarSign,
  ShieldAlert,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { analyticsService } from '../services/analyticsService'
import { transactionService } from '../services/transactionService'
import { getRiskLevel } from '../types/transaction'
import { useDashboardRefresh } from '../hooks/useDashboardRefresh'
import RiskBadge from '../components/common/RiskBadge'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateViews'

function formatMoney(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value)
}

function changeLabel(value: number) {
  return `${value >= 0 ? '↗' : '↘'} ${Math.abs(value).toFixed(1)}% vs previous period`
}

export default function OverviewPage() {
  const navigate = useNavigate()
  const refreshInterval = useDashboardRefresh()
  const summary = useQuery({ queryKey: ['summary', 7], queryFn: () => analyticsService.getSummary(7), refetchInterval: refreshInterval })
  const recent = useQuery({ queryKey: ['recent', 8], queryFn: () => transactionService.getRecent(8), refetchInterval: refreshInterval })
  const fraud = useQuery({ queryKey: ['fraud'], queryFn: () => analyticsService.getFraudTransactions(), refetchInterval: refreshInterval })
  const categories = useQuery({ queryKey: ['category-fraud'], queryFn: analyticsService.getCategoryFraud, refetchInterval: refreshInterval })
  const monthTrends = useQuery({ queryKey: ['month-trends'], queryFn: analyticsService.getMonthTrends, refetchInterval: refreshInterval })

  if (summary.isLoading) return <LoadingState />
  if (summary.isError) return <ErrorState />

  const data = summary.data!
  const fraudTransactions = fraud.data ?? []
  const highRisk = fraudTransactions.filter((transaction) => transaction.fraud_probability >= 0.9)
  const mediumRisk = fraudTransactions.filter((transaction) => transaction.fraud_probability >= 0.7 && transaction.fraud_probability < 0.9)
  const lowRisk = fraudTransactions.filter((transaction) => transaction.fraud_probability < 0.7)
  const riskData = [
    { name: 'High Risk', value: highRisk.length, color: '#ef4444' },
    { name: 'Medium Risk', value: mediumRisk.length, color: '#f59e0b' },
    { name: 'Low Risk', value: lowRisk.length, color: '#22c55e' },
  ].filter((item) => item.value > 0)

  const categoryData = Object.entries(categories.data ?? {})
    .map(([name, value]) => ({ name: name.replaceAll('_', ' '), value }))
    .sort((a, b) => b.value - a.value)

  const trendData = Object.entries(monthTrends.data ?? {}).map(([name, value]) => ({ name, value }))

  const kpis = [
    { title: 'Total Transactions', value: data.total_transactions.value.toLocaleString(), change: data.total_transactions.change, icon: CreditCard, tone: 'blue' },
    { title: 'Fraud Alerts', value: data.fraud_transactions.value.toLocaleString(), change: data.fraud_transactions.change, icon: ShieldAlert, tone: 'red' },
    { title: 'Fraud Rate', value: `${data.fraud_rate.value.toFixed(2)}%`, change: data.fraud_rate.change, icon: AlertTriangle, tone: 'orange' },
    { title: 'Total Amount', value: formatMoney(data.total_amount.value), change: data.total_amount.change, icon: DollarSign, tone: 'green' },
  ]

  return (
    <div className="dashboard-page">
      <section className="kpi-grid">
        {kpis.map((kpi) => {
          const Icon = kpi.icon
          return (
            <article className="kpi-card" key={kpi.title}>
              <div className={`kpi-icon ${kpi.tone}`}><Icon size={20} /></div>
              <div className="kpi-copy">
                <span>{kpi.title}</span>
                <strong>{kpi.value}</strong>
                <small className={kpi.change >= 0 ? 'positive' : 'negative'}>{changeLabel(kpi.change)}</small>
              </div>
            </article>
          )
        })}
      </section>

      <section className="dashboard-grid top-grid">
        <article className="panel">
          <div className="panel-header">
            <div>
              <h2>Fraud Trend</h2>
              <span>Fraudulent transactions by available date</span>
            </div>
          </div>
          <div className="chart-height">
            {trendData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendData} margin={{ left: -12, right: 12, top: 12 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf0f5" />
                  <XAxis dataKey="name" tick={{ fill: '#7b8494', fontSize: 11 }} tickLine={false} axisLine={false} />
                  <YAxis tick={{ fill: '#7b8494', fontSize: 11 }} tickLine={false} axisLine={false} allowDecimals={false} />
                  <Tooltip />
                  <Line type="monotone" dataKey="value" name="Fraud transactions" stroke="#ef4444" strokeWidth={2.5} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            ) : <EmptyState message="No fraud trend data is available." />}
          </div>
        </article>

        <article className="panel">
          <div className="panel-header">
            <div>
              <h2>Fraud Alerts Overview</h2>
              <span>Risk distribution from fraud predictions</span>
            </div>
          </div>
          <div className="risk-chart">
            {riskData.length ? (
              <>
                <div className="donut-wrap">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={riskData} dataKey="value" innerRadius={58} outerRadius={82} paddingAngle={2}>
                        {riskData.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                  <div className="donut-center"><strong>{fraudTransactions.length}</strong><span>Total</span></div>
                </div>
                <div className="risk-legend">
                  {riskData.map((item) => (
                    <div key={item.name}><span style={{ background: item.color }} /><strong>{item.name}</strong><b>{item.value}</b></div>
                  ))}
                </div>
              </>
            ) : <EmptyState message="No fraud alerts are available." />}
          </div>
        </article>
      </section>

      <section className="dashboard-grid bottom-grid">
        <article className="panel recent-panel">
          <div className="panel-header">
            <h2>Recent Transactions</h2>
            <button className="text-button" onClick={() => navigate('/transactions')}>View all <ArrowRight size={14} /></button>
          </div>
          {recent.isLoading ? <LoadingState /> : recent.isError ? <ErrorState /> : (
            recent.data?.length ? (
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Time</th><th>Transaction ID</th><th>Amount</th><th>Risk</th><th>Status</th></tr></thead>
                  <tbody>
                    {recent.data.map((transaction) => (
                      <tr key={transaction.id} onClick={() => navigate(`/transactions?transaction=${encodeURIComponent(transaction.trans_num)}`)}>
                        <td>{new Date(transaction.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</td>
                        <td className="mono">{transaction.trans_num}</td>
                        <td>{formatMoney(transaction.amt)}</td>
                        <td><RiskBadge risk={getRiskLevel(transaction.fraud_probability)} /></td>
                        <td><span className={String(transaction.prediction).toLowerCase().includes('fraud') ? 'status-fraud' : 'status-approved'}>{String(transaction.prediction).toLowerCase().includes('fraud') ? 'Flagged' : 'Approved'}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : <EmptyState message="No recent transactions are available." />
          )}
        </article>

        <article className="panel category-panel">
          <div className="panel-header"><h2>Top Fraud Categories</h2></div>
          <div className="category-chart">
            {categoryData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={categoryData} layout="vertical" margin={{ left: 18, right: 12 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#edf0f5" />
                  <XAxis type="number" tick={{ fill: '#7b8494', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <YAxis dataKey="name" type="category" width={100} tick={{ fill: '#526071', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Bar dataKey="value" name="Fraud transactions" fill="#ef4444" radius={[0, 5, 5, 0]} barSize={16} />
                </BarChart>
              </ResponsiveContainer>
            ) : <EmptyState message="No category data is available." />}
          </div>
        </article>
      </section>

      {highRisk.length > 0 && (
        <section className="high-risk-banner">
          <div className="high-risk-icon"><AlertTriangle size={20} /></div>
          <div>
            <strong>High-risk transaction detected</strong>
            <p>{highRisk[0].trans_num} · {formatMoney(highRisk[0].amt)} · {(highRisk[0].fraud_probability * 100).toFixed(1)}% fraud probability</p>
          </div>
          <button onClick={() => navigate(`/investigations?transaction=${encodeURIComponent(highRisk[0].trans_num)}`)}>Investigate</button>
        </section>
      )}
    </div>
  )
}
