import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { supabase } from '../lib/supabase.js'
import { useAuth } from '../context/AuthContext.jsx'
import './Login.css'

const PASSWORD_RULES = [
  { id: 'len',     short: 'Bitte auf mind. 8 Zeichen verlängern',                       label: 'Passwort muss mind. 8 Zeichen enthalten.',                   test: (p) => p.length >= 8 },
  { id: 'upper',   short: 'Bitte mind. einen Großbuchstaben hinzufügen',                label: 'Bitte mind. einen Großbuchstaben hinzufügen.',                test: (p) => /\p{Lu}/u.test(p) },
  { id: 'lower',   short: 'Bitte mind. einen Kleinbuchstaben hinzufügen',               label: 'Bitte mind. einen Kleinbuchstaben hinzufügen.',               test: (p) => /\p{Ll}/u.test(p) },
  { id: 'digit',   short: 'Bitte mind. eine Ziffer hinzufügen',                         label: 'Bitte mind. eine Ziffer hinzufügen.',                         test: (p) => /\p{N}/u.test(p) },
  { id: 'special', short: 'Bitte mind. ein Sonderzeichen (z. B. ! ? # %) hinzufügen',   label: 'Bitte mind. ein Sonderzeichen (z. B. ! ? # %) hinzufügen.',   test: (p) => /[^\p{L}\p{N}\s]/u.test(p) },
]

// ---------- Sperre bei Rate-Limit (Wartezeit mit Countdown) ----------
// Supabase sagt nicht, wann es wieder geht. Wir nehmen deshalb feste Wartezeiten:
//  requests = zu viele Versuche aus dem Netzwerk (füllt sich etwa alle 10 s um einen Versuch auf)
//  email    = Mail-Limit pro Stunde (Obergrenze)
const LOCK_SECONDS = { requests: 30, email: 600 }
const LOCK_KEY = 'cucino_auth_lock'

function rateLimitKind(err) {
  const msg = (err?.message || '').toLowerCase()
  if (err?.code === 'over_email_send_rate_limit' || msg.includes('email rate limit')) return 'email'
  if (err?.status === 429 || err?.code === 'over_request_rate_limit' || msg.includes('rate limit') || msg.includes('too many')) return 'requests'
  return null
}

function loadLock() {
  try {
    const l = JSON.parse(localStorage.getItem(LOCK_KEY))
    return l && l.until > Date.now() ? l : null
  } catch {
    return null
  }
}

function saveLock(l) {
  try {
    if (l) localStorage.setItem(LOCK_KEY, JSON.stringify(l))
    else localStorage.removeItem(LOCK_KEY)
  } catch {
    /* Speicher nicht verfügbar: Sperre gilt dann nur bis zum Neuladen */
  }
}

function formatWait(sec) {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${String(s).padStart(2, '0')} Min.`
}

function translateError(err) {
  const msg = (err?.message || '').toLowerCase()
  if (msg.includes('invalid login credentials')) return 'E-Mail oder Passwort stimmt nicht.'
  if (msg.includes('already registered')) return 'Für diese E-Mail-Adresse gibt es schon ein Konto. Bitte melde dich an.'
  if (msg.includes('email not confirmed')) return 'Bitte bestätige zuerst deine E-Mail-Adresse.'
  if (msg.includes('valid email') || msg.includes('invalid email')) return 'Bitte gib eine gültige E-Mail-Adresse ein.'
  if (msg.includes('failed to fetch') || msg.includes('network')) return 'Keine Verbindung. Bitte prüfe dein Internet.'
  // Passwort-Regeln, die Supabase serverseitig prüft (zu kurz, Zeichenarten fehlen, zu schwach)
  if (msg.includes('password')) return 'Das Passwort erfüllt die Anforderungen nicht. Bitte wähle ein stärkeres Passwort.'
  return 'Das hat nicht geklappt. Bitte versuche es noch einmal.'
}

const CheckIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M4 12.5l5 5L20 6.5" />
  </svg>
)

const ChevronIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M9 5l7 7-7 7" />
  </svg>
)

// Anmeldung und Registrierung (Supabase Auth).
// Nach erfolgreicher Anmeldung leitet diese Seite auf "/" weiter; App.jsx schickt neue Nutzer:innen
// von dort automatisch zum Fragebogen (onboarding_done = false).
export default function Login() {
  const { session } = useAuth()
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [info, setInfo] = useState('')
  const [lock, setLock] = useState(loadLock)
  const [now, setNow] = useState(Date.now())
  const isLogin = mode === 'login'
  const allRulesMet = PASSWORD_RULES.every((r) => r.test(password))

  // Sekundentakt, solange eine Sperre läuft
  useEffect(() => {
    if (!lock) return
    const t = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(t)
  }, [lock])

  if (session) return <Navigate to="/" replace />

  const remaining = lock ? Math.max(0, Math.ceil((lock.until - now) / 1000)) : 0
  // Die Mail-Sperre betrifft nur das Registrieren, das Anmelden bleibt möglich.
  const locked = remaining > 0 && (lock.kind === 'requests' || !isLogin)

  let lockText = ''
  if (locked) {
    lockText =
      lock.kind === 'email'
        ? `Aktuell werden zu viele Bestätigungs-E-Mails verschickt. Registrieren ist spätestens in ${formatWait(remaining)} wieder möglich. Anmelden mit einem bestehenden Konto geht weiterhin.`
        : `Zu viele Versuche in kurzer Zeit. Bitte warte noch ${formatWait(remaining)}.`
  }

  function startLock(kind) {
    const l = { kind, until: Date.now() + LOCK_SECONDS[kind] * 1000 }
    saveLock(l)
    setLock(l)
    setNow(Date.now())
  }

  function switchMode(next) {
    setMode(next)
    setError('')
    setInfo('')
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (locked) return
    setError('')
    setInfo('')

    // Beim Registrieren: erste nicht erfüllte Passwort-Regel als Meldung anzeigen
    if (!isLogin) {
      const failed = PASSWORD_RULES.find((r) => !r.test(password))
      if (failed) {
        setError(failed.label)
        return
      }
    }

    setBusy(true)
    try {
      if (isLogin) {
        const { error: authError } = await supabase.auth.signInWithPassword({ email: email.trim(), password })
        if (authError) throw authError
        // Weiterleitung passiert automatisch (siehe "if (session)" oben)
      } else {
        const { data, error: authError } = await supabase.auth.signUp({ email: email.trim(), password })
        if (authError) throw authError
        // Bei aktivierter E-Mail-Bestätigung meldet Supabase eine schon vergebene Adresse nicht als Fehler,
        // sondern liefert einen Nutzer ohne identities zurück.
        if (data.user && data.user.identities?.length === 0) {
          throw new Error('User already registered')
        }
        if (!data.session) {
          setInfo('Fast geschafft: Wir haben dir eine E-Mail geschickt. Bestätige deine Adresse und melde dich danach an.')
        }
      }
    } catch (err) {
      console.error(err)
      const kind = rateLimitKind(err)
      if (kind) startLock(kind)
      else setError(translateError(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <main className="auth-container">
        <section className="auth-hero">
          <span className="auth-hero-circle auth-hero-circle-light" />
          <span className="auth-hero-circle auth-hero-circle-dark" />
          <p className="auth-hero-label">Meal Companion</p>
          <h1 className="auth-hero-title">
            Was koche
            <br />
            ich <em>heute?</em>
          </h1>
          <p className="auth-hero-sub">
            Dein Vorrat, deine Vorlieben,
            <br />
            passende Rezepte.
          </p>
        </section>

        <div className="auth-toggle" role="tablist" aria-label="Anmelden oder registrieren">
          <button type="button" role="tab" aria-selected={isLogin} className={'auth-toggle-btn' + (isLogin ? ' active' : '')} onClick={() => switchMode('login')}>
            {isLogin && <CheckIcon />}
            Anmelden
          </button>
          <button type="button" role="tab" aria-selected={!isLogin} className={'auth-toggle-btn' + (!isLogin ? ' active' : '')} onClick={() => switchMode('register')}>
            {!isLogin && <CheckIcon />}
            Registrieren
          </button>
        </div>

        <form onSubmit={handleSubmit} noValidate>
          <label className="auth-field-label" htmlFor="auth-email">E-Mail-Adresse</label>
          <input
            id="auth-email"
            className="auth-field"
            type="email"
            autoComplete="email"
            placeholder="name@beispiel.at"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />

          <label className="auth-field-label" htmlFor="auth-password">Passwort</label>
          <input
            id="auth-password"
            className="auth-field"
            type="password"
            autoComplete={isLogin ? 'current-password' : 'new-password'}
            placeholder="••••••••"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {!isLogin && !allRulesMet && (
            <ul className="auth-pw-rules" aria-label="Anforderungen an das Passwort">
              {PASSWORD_RULES.map((r) => (
                <li key={r.id} className={r.test(password) ? 'ok' : ''}>{r.short}</li>
              ))}
            </ul>
          )}

          {locked && <p className="auth-message auth-message-error">{lockText}</p>}
          {!locked && error && <p className="auth-message auth-message-error" role="alert">{error}</p>}
          {info && <p className="auth-message auth-message-info" role="status">{info}</p>}

          <button type="submit" className="auth-cta" disabled={busy || locked || !email || !password}>
            <span>
              {locked
                ? `Erneut möglich in ${formatWait(remaining)}`
                : busy
                ? 'Einen Moment …'
                : isLogin
                ? 'Anmelden'
                : 'Registrieren'}
            </span>
            <span className="auth-cta-circle"><ChevronIcon /></span>
          </button>
        </form>

        <button type="button" className="auth-link" onClick={() => switchMode(isLogin ? 'register' : 'login')}>
          {isLogin ? 'Neu hier? Konto erstellen' : 'Schon ein Konto? Anmelden'}
        </button>

        <p className="auth-disclaimer">Die App ersetzt keine Ernährungsberatung und gibt keine medizinischen Ratschläge.</p>
      </main>
    </div>
  )
}
