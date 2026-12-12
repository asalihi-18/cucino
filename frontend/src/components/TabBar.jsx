import { NavLink, useLocation } from 'react-router-dom'

const icon = (path) => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{path}</svg>
)

const ICONS = {
  recipes: icon(<><path d="M6 3v7a2 2 0 0 0 2 2v9" /><path d="M10 3v7a2 2 0 0 1-2 2" /><path d="M8 3v5" /><path d="M17 21V3c-2 1-3 3.5-3 7h3" /></>),
  pantry: icon(<><rect x="6" y="3" width="12" height="18" rx="2" /><path d="M6 10h12" /><path d="M9 6.5v1M9 13v3" /></>),
  shopping: icon(<><path d="M3 4h2l2.4 11h10.2L20 8H6.2" /><circle cx="9" cy="19" r="1.4" /><circle cx="17" cy="19" r="1.4" /></>),
  profile: icon(<><circle cx="12" cy="8" r="4" /><path d="M4.5 20a7.5 7.5 0 0 1 15 0" /></>),
}

// Die vier Reiter: Rezepte (Startseite), Vorrat, Einkauf, Profil
export default function TabBar() {
  const { pathname } = useLocation()
  const tabs = [
    { to: '/', label: 'Rezepte', icon: ICONS.recipes, end: true },
    { to: '/pantry', label: 'Vorrat', icon: ICONS.pantry },
    { to: '/shopping', label: 'Einkauf', icon: ICONS.shopping },
    { to: '/profile', label: 'Profil', icon: ICONS.profile },
  ]
  return (
    <nav className="tabbar" aria-label="Hauptnavigation">
      {tabs.map((t) => (
        <NavLink key={t.to} to={t.to} end={t.end} className={({ isActive }) => (isActive || (t.to === '/' && pathname.startsWith('/recipes/')) || (t.to === '/profile' && pathname === '/library') ? 'active' : '')}>
          {t.icon}
          <span>{t.label}</span>
        </NavLink>
      ))}
    </nav>
  )
}
