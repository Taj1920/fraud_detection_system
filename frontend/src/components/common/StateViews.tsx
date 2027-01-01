export function LoadingState({ label = 'Loading data...' }: { label?: string }) {
  return (
    <div className="state-card" role="status">
      <span className="spinner" />
      <p>{label}</p>
    </div>
  )
}

export function ErrorState({ message = 'Unable to load data from the API.' }: { message?: string }) {
  return (
    <div className="state-card error" role="alert">
      <strong>Connection error</strong>
      <p>{message}</p>
    </div>
  )
}

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="state-card">
      <p>{message}</p>
    </div>
  )
}
