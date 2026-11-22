import { NavLink } from 'react-router-dom'

// Die vier Reiter: Rezepte (Startseite), Vorrat, Einkauf, Profil
export default function TabBar() {
  const tabs = [
    { to: '/', label: 'Rezepte', end: true },
    { to: '/pantry', label: 'Vorrat' },
    { to: '/shopping', label: 'Einkauf' },
    { to: '/profile', label: 'Profil' },
  ]
  return (
    <nav className="tabbar">
      {tabs.map((t) => (
        <NavLink key={t.to} to={t.to} end={t.end} className={({ isActive }) => (isActive ? 'active' : '')}>
          {t.label}
        </NavLink>
      ))}
    </nav>
  )
}
