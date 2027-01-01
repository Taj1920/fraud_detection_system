import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import {
  BarChart3,
  Bell,
  ChevronLeft,
  Menu,
  Search,
  Settings,
  Shield,
  TableProperties,
  X,
} from 'lucide-react'

const navigation = [
  { to: '/overview', label: 'Overview', icon: Shield },
  { to: '/transactions', label: 'Real-Time Transactions', icon: TableProperties },
  { to: '/alerts', label: 'Alerts', icon: Bell },
  { to: '/investigations', label: 'Investigation Hub', icon: Search },
  { to: '/analytics', label: 'Reports & Analytics', icon: BarChart3 },
  { to: '/settings', label: 'Settings', icon: Settings },
]

const pageTitles: Record<string, { title: string; subtitle: string }> = {
  '/overview': { title: 'Fraud Operations', subtitle: 'Real-time monitoring and analytics' },
  '/transactions': { title: 'Real-Time Transactions', subtitle: 'Monitor and analyze incoming transactions' },
  '/alerts': { title: 'Fraud Alerts', subtitle: 'Review suspicious transaction alerts' },
  '/investigations': { title: 'Investigation Hub', subtitle: 'Transaction investigation workspace' },
  '/analytics': { title: 'Reports & Analytics', subtitle: 'Fraud trends and transaction analytics' },
  '/settings': { title: 'Settings', subtitle: 'Display and dashboard preferences' },
}

export default function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const location = useLocation()
  const header = pageTitles[location.pathname] ?? pageTitles['/overview']

  return (
    <div className={`app-shell ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
        <div className="brand-row">
          <div className="brand-mark"><Shield size={21} /></div>
          <div className="brand-copy">
            <strong>Fraud Detection</strong>
            <span>Platform</span>
          </div>
          <button className="sidebar-close" onClick={() => setMobileOpen(false)} aria-label="Close navigation">
            <X size={20} />
          </button>
        </div>

        <nav className="sidebar-nav" aria-label="Primary navigation">
          {navigation.map((item) => {
            const Icon = item.icon
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </NavLink>
            )
          })}
        </nav>

        <button className="collapse-button" onClick={() => setCollapsed((value) => !value)}>
          <ChevronLeft size={18} />
          <span>Collapse</span>
        </button>
      </aside>

      {mobileOpen && <button className="sidebar-backdrop" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />}

      <main className="main-area">
        <header className="topbar">
          <button className="mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open navigation">
            <Menu size={22} />
          </button>
          <div>
            <h1>{header.title}</h1>
            <p>{header.subtitle}</p>
          </div>
          <div className="header-status">
            <div className="updated">
              <span>Last updated</span>
              <strong>{new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</strong>
            </div>
            <div className="live-badge"><span /> Live</div>
          </div>
        </header>
        <div className="page-content">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
