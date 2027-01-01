import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { AlertCircle, Search } from 'lucide-react'
import { transactionService } from '../services/transactionService'
import { getRiskLevel } from '../types/transaction'
import RiskBadge from '../components/common/RiskBadge'
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateViews'

function formatMoney(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

export default function InvestigationPage() {
  const [searchParams] = useSearchParams()
  const [transactionId, setTransactionId] = useState(searchParams.get('transaction') ?? '')

  const transaction = useQuery({
    queryKey: ['investigation', transactionId],
    queryFn: () => transactionService.getById(transactionId),
    enabled: Boolean(transactionId),
  })

  const data = transaction.data?.[0]

  return (
    <div className="investigation-page">
      <section className="investigation-search panel">
        <label className="search-field">
          <Search size={17} />
          <input value={transactionId} onChange={(event) => setTransactionId(event.target.value)} placeholder="Enter transaction ID" />
        </label>
      </section>

      <section className="panel investigation-content">
        {!transactionId ? <EmptyState message="Enter a transaction ID or open a transaction from Alerts or Transactions." /> :
          transaction.isLoading ? <LoadingState /> : transaction.isError ? <ErrorState /> :
            !data ? <EmptyState message="No transaction was found with that ID." /> : (
              <div className="investigation-grid">
                <article>
                  <div className="panel-header"><h2>Transaction Evidence</h2><RiskBadge risk={getRiskLevel(data.fraud_probability)} /></div>
                  <dl className="investigation-details">
                    <div><dt>Transaction ID</dt><dd>{data.trans_num}</dd></div>
                    <div><dt>Amount</dt><dd>{formatMoney(data.amt)}</dd></div>
                    <div><dt>Category</dt><dd>{data.category.replaceAll('_', ' ')}</dd></div>
                    <div><dt>Timestamp</dt><dd>{new Date(data.created_at).toLocaleString()}</dd></div>
                    <div><dt>Fraud Probability</dt><dd>{(data.fraud_probability * 100).toFixed(2)}%</dd></div>
                    <div><dt>Prediction</dt><dd>{data.prediction}</dd></div>
                    <div><dt>State</dt><dd>{data.state}</dd></div>
                    <div><dt>Distance</dt><dd>{data.distance.toFixed(2)} km</dd></div>
                  </dl>
                </article>
                <aside className="unsupported-panel">
                  <AlertCircle size={20} />
                  <div>
                    <strong>Investigation actions unavailable</strong>
                    <p>The backend does not currently provide investigation records, status updates, or persisted analyst notes.</p>
                  </div>
                </aside>
              </div>
            )}
      </section>
    </div>
  )
}
