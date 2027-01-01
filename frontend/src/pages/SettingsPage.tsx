import { useEffect, useState } from 'react'
import { Bell, Clock3, Monitor } from 'lucide-react'

export default function SettingsPage() {
  const [refreshInterval, setRefreshInterval] = useState(() => localStorage.getItem('fraud-refresh') ?? '30')
  const [denseRows, setDenseRows] = useState(() => localStorage.getItem('fraud-dense') === 'true')

  useEffect(() => {
    localStorage.setItem('fraud-refresh', refreshInterval)
    window.dispatchEvent(new Event('fraud-refresh-changed'))
  }, [refreshInterval])

  useEffect(() => {
    localStorage.setItem('fraud-dense', String(denseRows))
    document.documentElement.classList.toggle('dense-rows', denseRows)
  }, [denseRows])

  return (
    <div className="settings-page">
      <section className="panel settings-panel">
        <div className="settings-section">
          <div className="settings-heading"><Monitor size={20} /><div><h2>Display preferences</h2><p>Preferences are stored on this device.</p></div></div>
          <label className="setting-row">
            <div><strong>Compact table rows</strong><span>Reduce vertical spacing in transaction tables.</span></div>
            <input type="checkbox" checked={denseRows} onChange={(event) => setDenseRows(event.target.checked)} />
          </label>
          <label className="setting-row">
            <div><strong><Clock3 size={15} /> Dashboard refresh interval</strong><span>Preference saved locally.</span></div>
            <select value={refreshInterval} onChange={(event) => setRefreshInterval(event.target.value)}>
              <option value="3">3 seconds</option>
              <option value="5">5 seconds</option>
              <option value="15">15 seconds</option>
              <option value="30">30 seconds</option>
              <option value="60">1 minute</option>
            </select>
          </label>
        </div>

        <div className="settings-section">
          <div className="settings-heading"><Bell size={20} /><div><h2>Notifications</h2><p>Notification delivery is not supported by the existing backend.</p></div></div>
        </div>

        <div className="settings-section">
          <div className="settings-heading"><div><h2>Analyst profile</h2><p>Profile information is not available from the existing API.</p></div></div>
        </div>
      </section>
    </div>
  )
}
