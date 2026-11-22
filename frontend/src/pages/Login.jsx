import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { supabase } from '../lib/supabase.js'
import { useAuth } from '../context/AuthContext.jsx'
import PrimaryButton from '../components/PrimaryButton.jsx'

// Phase 2: Anmeldung und Registrierung. Funktioniert bereits mit Supabase Auth.
// Nach der Registrierung leitet App.jsx automatisch zum Fragebogen weiter (onboarding_done = false).
export default function Login() {
  const { session } = useAuth()
  const navigate = useNavigate()
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [info, setInfo] = useState('')
  const [busy, setBusy] = useState(false)

  if (session) return <Navigate to="/" replace />

  async function submit(e) {
    e.preventDefault()
    setError(''); setInfo(''); setBusy(true)
    const fn = mode === 'login' ? supabase.auth.signInWithPassword : supabase.auth.signUp
    const { data, error } = await fn.call(supabase.auth, { email, password })
    setBusy(false)
    if (error) return setError(error.message)
    if (mode === 'register' && !data.session) {
      return setInfo('Bitte bestätige deine E-Mail-Adresse über den Link, den wir dir geschickt haben.')
    }
    navigate('/')
  }

  return (
    <div className="page">
      <h1>Was koche ich <em>heute</em>?</h1>
      <p className="muted">Dein Vorrat, deine Vorlieben, passende Rezepte.</p>

      <div className="chips" style={{ margin: '20px 0' }}>
        <button className={`chip${mode === 'login' ? ' selected' : ''}`} onClick={() => setMode('login')}>Anmelden</button>
        <button className={`chip${mode === 'register' ? ' selected' : ''}`} onClick={() => setMode('register')}>Registrieren</button>
      </div>

      <form onSubmit={submit} style={{ display: 'grid', gap: 12 }}>
        <input className="field" type="email" placeholder="E-Mail-Adresse" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input className="field" type="password" placeholder="Passwort (mind. 6 Zeichen)" value={password} onChange={(e) => setPassword(e.target.value)} minLength={6} required />
        {error && <div className="error">{error}</div>}
        {info && <div className="muted">{info}</div>}
        <PrimaryButton type="submit" disabled={busy}>{mode === 'login' ? 'Anmelden' : 'Konto erstellen'}</PrimaryButton>
      </form>

      <p className="muted" style={{ marginTop: 24 }}>Die App ersetzt keine Ernährungsberatung und gibt keine medizinischen Ratschläge.</p>
    </div>
  )
}
