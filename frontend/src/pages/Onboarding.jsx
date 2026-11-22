import { useNavigate } from 'react-router-dom'
import PrimaryButton from '../components/PrimaryButton.jsx'

// TODO Phase 2: Fragebogen in 3 Schritten mit ProgressBar, Chip und Stepper
//   1. Allergien und Unverträglichkeiten, Ernährungsweise
//   2. "Das mag ich" / "Das mag ich nicht", Haushaltsgröße
//   3. Kochzeit, Geschmacksrichtung, persönliche Ziele
// Speichern über das Backend (PUT /profile) und danach refreshProfile() aus useAuth() aufrufen.
// Danach weiter zu /swipe.
export default function Onboarding() {
  const navigate = useNavigate()
  return (
    <div className="page">
      <h1>Dein Profil</h1>
      <p className="muted">Hier entsteht der Fragebogen (Phase 2).</p>
      <PrimaryButton onClick={() => navigate('/swipe')}>Weiter</PrimaryButton>
    </div>
  )
}
