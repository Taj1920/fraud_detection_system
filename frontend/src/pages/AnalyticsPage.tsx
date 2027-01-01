import { useQuery } from '@tanstack/react-query'
import { Download } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { analyticsService } from '../services/analyticsService'
import { getRiskLevel } from '../types/transaction'
import { useDashboardRefresh } from '../hooks/useDashboardRefresh'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateViews'

function downloadCsv(filename: string, rows: Record<string, string | number>[]) {
  if (!rows.length) return
  const headers = Object.keys(rows[0])
  const csv = [
    headers.join(','),
    ...rows.map((row) => headers.map((header) => JSON.stringify(row[header] ?? '')).join(',')),
  ].join('\n')
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8;' }))
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}

export default function AnalyticsPage() {
  const refreshInterval = useDashboardRefresh()
  const summary = useQuery({ queryKey: ['analytics-summary', 30], queryFn: () => analyticsService.getSummary(30), refetchInterval: refreshInterval })
  const category = useQuery({ queryKey: ['analytics-category'], queryFn: analyticsService.getCategoryFraud, refetchInterval: refreshInterval })
  const hourly = useQuery({ queryKey: ['analytics-hourly'], queryFn: analyticsService.getHourlyTransactions, refetchInterval: refreshInterval })
  const fraud = useQuery({ queryKey: ['analytics-fraud'], queryFn: analyticsService.getFraudTransactions, refetchInterval: refreshInterval })
  const monthly = useQuery({ queryKey: ['analytics-monthly'], queryFn: analyticsService.getMonthTrends, refetchInterval: refreshInterval })

  if (summary.isLoading) return <LoadingState />
  if (summary.isError) return <ErrorState />

  const categoryData = Object.entries(category.data ?? {}).map(([name, value]) => ({ name: name.replaceAll('_', ' '), value }))
  const hourlyData = Object.entries(hourly.data ?? {})
    .map(([hour, amount]) => ({ hour: `${hour.padStart(2, '0')}:00`, amount }))
    .sort((a, b) => a.hour.localeCompare(b.hour))
  const monthlyData = Object.entries(monthly.data ?? {}).map(([month, value]) => ({ month, value }))
  const fraudTransactions = fraud.data ?? []
  const riskData = [
    { name: 'High Risk', value: fraudTransactions.filter((row) => getRiskLevel(row.fraud_probability) === 'High Risk').length, color: '#ef4444' },
    { name: 'Medium Risk', value: fraudTransactions.filter((row) => getRiskLevel(row.fraud_probability) === 'Medium Risk').length, color: '#f59e0b' },
    { name: 'Low Risk', value: fraudTransactions.filter((row) => getRiskLevel(row.fraud_probability) === 'Low Risk').length, color: '#22c55e' },
  ].filter((item) => item.value > 0)

  const exportRows = [
    ...categoryData.map((row) => ({ metric: 'fraud_by_category', name: row.name, value: row.value })),
    ...riskData.map((row) => ({ metric: 'fraud_by_risk', name: row.name, value: row.value })),
  ]

  return (
    <div className="analytics-page">
      <section className="analytics-summary">
        <article><span>Transactions · 30 days</span><strong>{summary.data!.total_transactions.value.toLocaleString()}</strong></article>
        <article><span>Fraud transactions</span><strong>{summary.data!.fraud_transactions.value.toLocaleString()}</strong></article>
        <article><span>Fraud rate</span><strong>{summary.data!.fraud_rate.value.toFixed(2)}%</strong></article>
        <article><span>Total amount</span><strong>${summary.data!.total_amount.value.toLocaleString()}</strong></article>
        <button className="export-button" onClick={() => downloadCsv('fraud-analytics.csv', exportRows)} disabled={!exportRows.length}>
          <Download size={16} /> Export CSV
        </button>
      </section>

      <section className="analytics-grid">
        <article className="panel">
          <div className="panel-header"><h2>Fraud by Category</h2></div>
          <div className="chart-height">
            {categoryData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={categoryData} layout="vertical" margin={{ left: 18, right: 12 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#edf0f5" />
                  <XAxis type="number" axisLine={false} tickLine={false} tick={{ fill: '#7b8494', fontSize: 11 }} allowDecimals={false} />
                  <YAxis dataKey="name" type="category" width={105} axisLine={false} tickLine={false} tick={{ fill: '#526071', fontSize: 11 }} />
                  <Tooltip /><Bar dataKey="value" name="Fraud transactions" fill="#ef4444" radius={[0, 5, 5, 0]} barSize={16} />
                </BarChart>
              </ResponsiveContainer>
            ) : <EmptyState message="No category analytics are available." />}
          </div>
        </article>

        <article className="panel">
          <div className="panel-header"><h2>Fraud by Risk Level</h2></div>
          <div className="analytics-donut">
            {riskData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={riskData} dataKey="value" innerRadius={58} outerRadius={82}>
                    {riskData.map((item) => <Cell key={item.name} fill={item.color} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : <EmptyState message="No risk analytics are available." />}
          </div>
        </article>

        <article className="panel wide">
          <div className="panel-header"><h2>Available Hourly Fraud Amount</h2></div>
          <div className="chart-height">
            {hourlyData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={hourlyData} margin={{ left: -12, right: 12 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf0f5" />
                  <XAxis dataKey="hour" axisLine={false} tickLine={false} tick={{ fill: '#7b8494', fontSize: 10 }} />
                  <YAxis axisLine={false} tickLine={false} tick={{ fill: '#7b8494', fontSize: 11 }} />
                  <Tooltip /><Bar dataKey="amount" name="Amount" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : <EmptyState message="No hourly analytics are available." />}
          </div>
        </article>

        <article className="panel wide">
          <div className="panel-header"><h2>Available Monthly Fraud Counts</h2></div>
          <div className="chart-height">
            {monthlyData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={monthlyData} margin={{ left: -12, right: 12 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf0f5" />
                  <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fill: '#7b8494', fontSize: 10 }} />
                  <YAxis axisLine={false} tickLine={false} tick={{ fill: '#7b8494', fontSize: 11 }} allowDecimals={false} />
                  <Tooltip /><Bar dataKey="value" name="Fraud transactions" fill="#ef4444" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : <EmptyState message="No monthly fraud analytics are available." />}
          </div>
        </article>
      </section>
    </div>
  )
}
