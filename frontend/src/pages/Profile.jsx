import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

// TODO Phase 9: Angaben aus dem Fragebogen ändern (Chip, Stepper wiederverwenden), gespeicherte und bewertete Rezepte.
export default function Profile() {
  const { session, signOut } = useAuth()
  return (
    <div className="page">
      <h1>Profil</h1>
      <p className="muted">Angemeldet als {session?.user.email}</p>
      <p><Link to="/library">Bibliothek mit allen Rezepten</Link></p>
      <p><Link to="/swipe">Rezepte entdecken (Swipe)</Link></p>
      <button className="chip" onClick={signOut}>Abmelden</button>
    </div>
  )
}
