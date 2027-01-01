import { useEffect, useState } from 'react'

export function useDashboardRefresh() {
  const readInterval = () => {
    const saved = Number(localStorage.getItem('fraud-refresh') ?? '30')
    return [3, 5, 15, 30, 60].includes(saved) ? saved * 1_000 : 30_000
  }

  const [interval, setInterval] = useState(readInterval)

  useEffect(() => {
    const handleChange = () => setInterval(readInterval())
    window.addEventListener('fraud-refresh-changed', handleChange)
    window.addEventListener('storage', handleChange)
    return () => {
      window.removeEventListener('fraud-refresh-changed', handleChange)
      window.removeEventListener('storage', handleChange)
    }
  }, [])

  return interval
}
