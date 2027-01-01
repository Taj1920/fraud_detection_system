import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { ChevronLeft, ChevronRight, RefreshCw, Search, X } from 'lucide-react'
import { transactionService } from '../services/transactionService'
import type { Transaction } from '../types/transaction'
import { getRiskLevel } from '../types/transaction'
import RiskBadge from '../components/common/RiskBadge'
import { useDashboardRefresh } from '../hooks/useDashboardRefresh'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateViews'

const PAGE_SIZE = 10

function formatMoney(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

export default function TransactionsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [search, setSearch] = useState('')
  const [risk, setRisk] = useState('All')
  const [prediction, setPrediction] = useState('All')
  const [sort, setSort] = useState('Newest')
  const [page, setPage] = useState(1)
  const [selectedId, setSelectedId] = useState(searchParams.get('transaction'))
  const refreshInterval = useDashboardRefresh()

  const transactions = useQuery({
    queryKey: ['transactions'],
    queryFn: transactionService.getAll,
    refetchInterval: refreshInterval,
  })

  const filtered = useMemo(() => {
    let rows = [...(transactions.data ?? [])]
    if (search.trim()) {
      const needle = search.trim().toLowerCase()
      rows = rows.filter((row) => row.trans_num.toLowerCase().includes(needle) || row.category.toLowerCase().includes(needle))
    }
    if (risk !== 'All') rows = rows.filter((row) => getRiskLevel(row.fraud_probability) === risk)
    if (prediction !== 'All') rows = rows.filter((row) => row.prediction === prediction)
    rows.sort((a, b) => sort === 'Newest'
      ? new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      : b.amt - a.amt)
    return rows
  }, [transactions.data, search, risk, prediction, sort])

  const pageCount = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE))
  const safePage = Math.min(page, pageCount)
  const rows = filtered.slice((safePage - 1) * PAGE_SIZE, safePage * PAGE_SIZE)
  const selected = filtered.find((row) => row.trans_num === selectedId) ?? transactions.data?.find((row) => row.trans_num === selectedId)

  const openTransaction = (transaction: Transaction) => {
    setSelectedId(transaction.trans_num)
    setSearchParams({ transaction: transaction.trans_num })
  }

  const closeTransaction = () => {
    setSelectedId(null)
    setSearchParams({})
  }

  return (
    <div className="transactions-page">
      <section className="filters-card">
        <label className="search-field">
          <Search size={17} />
          <input value={search} onChange={(event) => { setSearch(event.target.value); setPage(1) }} placeholder="Search by transaction ID or category" />
        </label>
        <label className="filter-field">
          <span>Risk Level</span>
          <select value={risk} onChange={(event) => { setRisk(event.target.value); setPage(1) }}>
            <option>All</option><option>High Risk</option><option>Medium Risk</option><option>Low Risk</option>
          </select>
        </label>
        <label className="filter-field">
          <span>Prediction</span>
          <select value={prediction} onChange={(event) => { setPrediction(event.target.value); setPage(1) }}>
            <option>All</option><option>Fraud</option><option>Not Fraud</option>
          </select>
        </label>
        <label className="filter-field">
          <span>Sort</span>
          <select value={sort} onChange={(event) => setSort(event.target.value)}>
            <option>Newest</option><option>Highest Amount</option>
          </select>
        </label>
        <button className="refresh-button" onClick={() => transactions.refetch()} disabled={transactions.isFetching}>
          <RefreshCw size={16} className={transactions.isFetching ? 'spinning' : ''} /> Refresh
        </button>
      </section>

      <section className="panel transaction-table-panel">
        {transactions.isLoading ? <LoadingState /> : transactions.isError ? <ErrorState /> : (
          filtered.length ? (
            <>
              <div className="table-wrap">
                <table className="transaction-table">
                  <thead>
                    <tr><th>Transaction ID</th><th>Category</th><th>Amount</th><th>Fraud Probability</th><th>Risk Level</th><th>Prediction</th><th>Timestamp</th><th>Action</th></tr>
                  </thead>
                  <tbody>
                    {rows.map((transaction) => (
                      <tr key={transaction.id}>
                        <td className="mono">{transaction.trans_num}</td>
                        <td>{transaction.category.replaceAll('_', ' ')}</td>
                        <td>{formatMoney(transaction.amt)}</td>
                        <td>{(transaction.fraud_probability * 100).toFixed(1)}%</td>
                        <td><RiskBadge risk={getRiskLevel(transaction.fraud_probability)} /></td>
                        <td><span className={String(transaction.prediction).toLowerCase().includes('fraud') ? 'prediction-fraud' : 'prediction-safe'}>{String(transaction.prediction).toLowerCase().includes('fraud') ? 'Fraud' : 'Not Fraud'}</span></td>
                        <td>{new Date(transaction.created_at).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}</td>
                        <td><button className="row-action" onClick={() => openTransaction(transaction)}>View</button></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="pagination">
                <span>Showing {((safePage - 1) * PAGE_SIZE) + 1}-{Math.min(safePage * PAGE_SIZE, filtered.length)} of {filtered.length} transactions</span>
                <div>
                  <button disabled={safePage === 1} onClick={() => setPage(safePage - 1)}><ChevronLeft size={16} /></button>
                  <span>{safePage} / {pageCount}</span>
                  <button disabled={safePage === pageCount} onClick={() => setPage(safePage + 1)}><ChevronRight size={16} /></button>
                </div>
              </div>
            </>
          ) : <EmptyState message="No transactions match the current filters." />
        )}
      </section>

      {selected && (
        <aside className="detail-drawer" aria-label="Transaction details">
          <div className="drawer-header">
            <div><span>Transaction details</span><h2>{selected.trans_num}</h2></div>
            <button onClick={closeTransaction} aria-label="Close details"><X size={20} /></button>
          </div>
          <div className="drawer-body">
            <div className="detail-hero">
              <span>Amount</span><strong>{formatMoney(selected.amt)}</strong>
            </div>
            <dl>
              <div><dt>Transaction ID</dt><dd>{selected.trans_num}</dd></div>
              <div><dt>Category</dt><dd>{selected.category.replaceAll('_', ' ')}</dd></div>
              <div><dt>Timestamp</dt><dd>{new Date(selected.created_at).toLocaleString()}</dd></div>
              <div><dt>Fraud Probability</dt><dd>{(selected.fraud_probability * 100).toFixed(2)}%</dd></div>
              <div><dt>Risk Level</dt><dd><RiskBadge risk={getRiskLevel(selected.fraud_probability)} /></dd></div>
              <div><dt>Prediction</dt><dd>{selected.prediction}</dd></div>
              <div><dt>State</dt><dd>{selected.state}</dd></div>
              <div><dt>Distance</dt><dd>{selected.distance.toFixed(2)} km</dd></div>
              <div><dt>Age</dt><dd>{selected.age}</dd></div>
            </dl>
          </div>
        </aside>
      )}
    </div>
  )
}
