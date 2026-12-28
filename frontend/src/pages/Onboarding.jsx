import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Chip from '../components/Chip.jsx'
import Stepper from '../components/Stepper.jsx'
import { api } from '../api/backend.js'
import { useAuth } from '../context/AuthContext.jsx'
import {
  ALLERGENS, COOK_TIMES, DIETS, DISLIKES, GOALS, HOUSEHOLD_MAX, HOUSEHOLD_MIN, LIKES, TASTES,
} from '../lib/profileOptions.js'
import './Onboarding.css'

const STEPS = 3

const EMPTY = {
  allergens: [],
  diet: 'alles',
  likes: [],
  dislikes: [],
  household_size: 2,
  max_cook_minutes: undefined, // undefined = noch nicht gewählt, null = "60+ min"
  tastes: [],
  goals: [],
}

const toggle = (list, value) => (list.includes(value) ? list.filter((v) => v !== value) : [...list, value])

const ArrowIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M5 12h14M13 6l6 6-6 6" />
  </svg>
)
const CheckIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M4 12.5l5 5L20 6.5" />
  </svg>
)
const BackIcon = () => (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M15 5l-7 7 7 7" />
  </svg>
)
const LockIcon = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <rect x="5" y="11" width="14" height="10" rx="2" /><path d="M8 11V7a4 4 0 0 1 8 0v4" />
  </svg>
)

// Profil-Fragebogen (Feature 2) in drei Schritten:
//   1. Unverträglichkeiten & Allergien, Ernährungsweise
//   2. Das mag ich / Das mag ich nicht, Haushaltsgröße
//   3. Kochzeit, Geschmacksrichtung, Ziele
// Gespeichert wird erst am Ende über PUT /profile. Danach geht es weiter zum Swipen.
export default function Onboarding() {
  const navigate = useNavigate()
  const { profile, refreshProfile } = useAuth()
  const [step, setStep] = useState(1)
  const [answers, setAnswers] = useState(EMPTY)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  // Wer den Fragebogen schon einmal ausgefüllt hat, sieht die bisherigen Angaben.
  useEffect(() => {
    if (!profile?.onboarding_done) return
    api('/profile').then((p) => setAnswers({ ...EMPTY, ...p })).catch(() => {})
  }, [profile?.onboarding_done])

  useEffect(() => { window.scrollTo(0, 0) }, [step])

  const set = (key, value) => setAnswers((a) => ({ ...a, [key]: value }))
  const toggleIn = (key, value) => setAnswers((a) => ({ ...a, [key]: toggle(a[key], value) }))

  const cookChosen = answers.max_cook_minutes !== undefined

  async function save() {
    setSaving(true)
    setError('')
    try {
      await api('/profile', { method: 'PUT', body: JSON.stringify(answers) })
      await refreshProfile()
      navigate('/swipe', { replace: true })
    } catch (err) {
      setError(
        (err.message || '').toLowerCase().includes('failed to fetch')
          ? 'Keine Verbindung zum Server. Bitte versuche es gleich noch einmal.'
          : 'Dein Profil konnte nicht gespeichert werden. Bitte versuche es noch einmal.',
      )
      setSaving(false)
    }
  }

  return (
    <div className="ob-page">
      <div className="ob-container">
        <header className="ob-top">
          <button
            type="button"
            className="ob-back"
            aria-label="Zurück"
            onClick={() => setStep((s) => s - 1)}
            style={{ visibility: step > 1 ? 'visible' : 'hidden' }}
          >
            <BackIcon />
          </button>
          <div className="ob-progress" role="progressbar" aria-valuemin={1} aria-valuemax={STEPS} aria-valuenow={step}
            aria-label="Fortschritt im Fragebogen">
            {Array.from({ length: STEPS }, (_, i) => (
              <span key={i} className={i < step ? 'done' : ''} />
            ))}
          </div>
          <span className="ob-count">{step} von {STEPS}</span>
        </header>

        <main className="ob-main">
          {step === 1 && (
            <>
              <h1 className="ob-title">Dein <em>Profil</em></h1>
              <p className="ob-sub">Damit Rezepte zu dir passen. Jederzeit änderbar.</p>

              <section className="ob-section">
                <h2>Unverträglichkeiten &amp; Allergien</h2>
                <div className="chips">
                  {ALLERGENS.map((a) => (
                    <Chip key={a} label={a} selected={answers.allergens.includes(a)} onClick={() => toggleIn('allergens', a)} />
                  ))}
                </div>
                <p className="ob-hint"><LockIcon /> Gerichte mit diesen Zutaten schlägt die App nie vor.</p>
              </section>

              <section className="ob-section">
                <h2 id="ob-diet">Ernährungsweise</h2>
                <div className="ob-tiles" role="radiogroup" aria-labelledby="ob-diet">
                  {DIETS.map((d) => (
                    <button
                      key={d.value}
                      type="button"
                      role="radio"
                      aria-checked={answers.diet === d.value}
                      className={`ob-tile${answers.diet === d.value ? ' selected' : ''}`}
                      onClick={() => set('diet', d.value)}
                    >
                      {d.label}
                    </button>
                  ))}
                </div>
              </section>
            </>
          )}

          {step === 2 && (
            <>
              <h1 className="ob-title">Dein <em>Geschmack</em></h1>
              <p className="ob-sub">Diese Auswahl steuert, welche Zutaten bevorzugt oder gemieden werden.</p>

              <section className="ob-section">
                <h2>Das mag ich</h2>
                <div className="chips">
                  {LIKES.map((g) => (
                    <Chip key={g} label={g} tone="blue" selected={answers.likes.includes(g)} onClick={() => toggleIn('likes', g)} />
                  ))}
                </div>
              </section>

              <section className="ob-section">
                <h2>Das mag ich nicht</h2>
                <div className="chips">
                  {DISLIKES.map((g) => (
                    <Chip key={g} label={g} selected={answers.dislikes.includes(g)} onClick={() => toggleIn('dislikes', g)} />
                  ))}
                </div>
              </section>

              <section className="ob-section">
                <h2>Haushaltsgröße</h2>
                <div className="ob-household">
                  <span>Personen im Haushalt</span>
                  <Stepper
                    label="Personen im Haushalt"
                    value={answers.household_size}
                    min={HOUSEHOLD_MIN}
                    max={HOUSEHOLD_MAX}
                    onChange={(v) => set('household_size', v)}
                  />
                </div>
              </section>
            </>
          )}

          {step === 3 && (
            <>
              <h1 className="ob-title">Fast <em>geschafft</em></h1>
              <p className="ob-sub">Noch drei Angaben, dann zeigt dir die App erste Rezepte zum Wischen.</p>

              <section className="ob-section">
                <h2 id="ob-cook">Kochzeit pro Gericht</h2>
                <div className="chips ob-cook" role="radiogroup" aria-labelledby="ob-cook">
                  {COOK_TIMES.map((c) => {
                    const sel = answers.max_cook_minutes === c.value
                    return (
                      <button key={c.label} type="button" role="radio" aria-checked={sel}
                        className={`chip${sel ? ' selected' : ''}`} onClick={() => set('max_cook_minutes', c.value)}>
                        {c.label}
                      </button>
                    )
                  })}
                </div>
              </section>

              <section className="ob-section">
                <h2>Geschmacksrichtung</h2>
                <div className="chips">
                  {TASTES.map((t) => (
                    <Chip key={t} label={t} selected={answers.tastes.includes(t)} onClick={() => toggleIn('tastes', t)} />
                  ))}
                </div>
              </section>

              <section className="ob-section">
                <h2>Deine Ziele</h2>
                <div className="chips ob-goals">
                  {GOALS.map((g) => (
                    <Chip key={g.value} label={g.label} selected={answers.goals.includes(g.value)}
                      onClick={() => toggleIn('goals', g.value)} />
                  ))}
                </div>
                <p className="ob-hint">Rezepte, die zu deinen Zielen passen, stehen weiter oben.</p>
              </section>
            </>
          )}
        </main>

        <footer className="ob-footer">
          {error && <p className="ob-error" role="alert">{error}</p>}

          {step < STEPS ? (
            <button type="button" className="ob-cta" onClick={() => setStep((s) => s + 1)}>
              <span>Weiter</span>
              <span className="ob-cta-circle"><ArrowIcon /></span>
            </button>
          ) : (
            <button type="button" className="ob-cta" onClick={save} disabled={saving || !cookChosen}>
              <span>{saving ? 'Wird gespeichert …' : 'Profil speichern'}</span>
              <span className="ob-cta-circle"><CheckIcon /></span>
            </button>
          )}

          {step === 1 && (
            <p className="ob-note">Die App ersetzt keine Ernährungsberatung und gibt keine medizinischen Ratschläge.</p>
          )}
          {step === STEPS && (
            <p className="ob-note">
              {cookChosen ? 'Du kannst alle Angaben später im Profil ändern.' : 'Bitte wähle noch eine Kochzeit.'}
            </p>
          )}
        </footer>
      </div>
    </div>
  )
}
