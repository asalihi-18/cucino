import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Chip from '../components/Chip.jsx'
import Stepper from '../components/Stepper.jsx'
import { api } from '../api/backend.js'
import { useAuth } from '../context/AuthContext.jsx'
import { supabase } from '../lib/supabase.js'
import {
  ALLERGENS, COOK_TIMES, DIETS, DISLIKES, GOALS, HOUSEHOLD_MAX, HOUSEHOLD_MIN, LIKES, TASTES,
} from '../lib/profileOptions.js'
import './Onboarding.css' // Chips, Kacheln, Abschnitte und Buttons wie im Fragebogen
import './Profile.css'

const toggle = (list, value) => (list.includes(value) ? list.filter((v) => v !== value) : [...list, value])
const sorted = (list) => [...list].sort()

// Antwort von GET /profile in die Form bringen, mit der die Seite arbeitet
function fromApi(p) {
  return {
    allergens: p.allergens ?? [],
    diet: p.diet ?? 'alles',
    likes: p.likes ?? [],
    dislikes: p.dislikes ?? [],
    household_size: p.household_size ?? 2,
    max_cook_minutes: p.max_cook_minutes ?? null, // null = "60+ min"
    tastes: p.tastes ?? [],
    goals: p.goals ?? [],
  }
}

// Zum Erkennen von Änderungen: Die Reihenfolge der Auswahl spielt keine Rolle
const fingerprint = (a) =>
  JSON.stringify({
    ...a,
    allergens: sorted(a.allergens),
    likes: sorted(a.likes),
    dislikes: sorted(a.dislikes),
    tastes: sorted(a.tastes),
    goals: sorted(a.goals),
  })

const isNetworkError = (err) => (err?.message || '').toLowerCase().includes('failed to fetch')

const CheckIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M4 12.5l5 5L20 6.5" />
  </svg>
)
const LockIcon = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <rect x="5" y="11" width="14" height="10" rx="2" /><path d="M8 11V7a4 4 0 0 1 8 0v4" />
  </svg>
)

// Profil (Feature 1): alle Angaben aus dem Fragebogen ansehen und jederzeit ändern, dazu Abmelden und Konto löschen.
// Gespeichert wird mit PUT /profile (dasselbe wie im Fragebogen).
export default function Profile() {
  const { session, signOut, refreshProfile } = useAuth()
  const [answers, setAnswers] = useState(null)
  const [baseline, setBaseline] = useState('')
  const [loadError, setLoadError] = useState('')
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState('')
  const [justSaved, setJustSaved] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [deleteError, setDeleteError] = useState('')

  function load() {
    setLoadError('')
    api('/profile')
      .then((p) => {
        const a = fromApi(p)
        setAnswers(a)
        setBaseline(fingerprint(a))
      })
      .catch(() => setLoadError('Dein Profil konnte nicht geladen werden. Bitte prüfe die Verbindung und versuche es noch einmal.'))
  }
  useEffect(load, [])

  // Esc schließt die Sicherheitsabfrage
  useEffect(() => {
    if (!confirmOpen) return
    const onKey = (e) => { if (e.key === 'Escape' && !deleting) setConfirmOpen(false) }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [confirmOpen, deleting])

  const changed = answers ? fingerprint(answers) !== baseline : false

  const set = (key, value) => { setAnswers((a) => ({ ...a, [key]: value })); setJustSaved(false) }
  const toggleIn = (key, value) => { setAnswers((a) => ({ ...a, [key]: toggle(a[key], value) })); setJustSaved(false) }

  async function save() {
    setSaving(true)
    setSaveError('')
    try {
      const out = await api('/profile', { method: 'PUT', body: JSON.stringify(answers) })
      const a = fromApi(out)
      setAnswers(a)
      setBaseline(fingerprint(a))
      setJustSaved(true)
      await refreshProfile()
    } catch (err) {
      setSaveError(
        isNetworkError(err)
          ? 'Keine Verbindung zum Server. Bitte versuche es gleich noch einmal.'
          : 'Deine Änderungen konnten nicht gespeichert werden. Bitte versuche es noch einmal.',
      )
    } finally {
      setSaving(false)
    }
  }

  async function deleteAccount() {
    setDeleting(true)
    setDeleteError('')
    try {
      await api('/account', { method: 'DELETE' })
      // Das Konto gibt es nicht mehr: nur die lokale Sitzung beenden. App.jsx leitet danach zum Login.
      await supabase.auth.signOut({ scope: 'local' })
    } catch (err) {
      setDeleteError(
        isNetworkError(err) ? 'Keine Verbindung zum Server. Bitte versuche es gleich noch einmal.' : err.message || 'Das Konto konnte nicht gelöscht werden.',
      )
      setDeleting(false)
    }
  }

  return (
    <div className="ob-page pf-page">
      <div className="ob-container">
        <section className="pf-hero">
          <span className="pf-hero-circle pf-hero-circle-light" />
          <span className="pf-hero-circle pf-hero-circle-dark" />
          <p className="pf-hero-label">Meal Companion</p>
          <h1 className="pf-hero-title">Dein <em>Profil</em></h1>
          <p className="pf-hero-sub">
            Damit Rezepte zu dir passen.
            <br />
            Jederzeit änderbar.
          </p>
        </section>

        {loadError && (
          <div className="pf-loaderror">
            <p className="ob-error" role="alert">{loadError}</p>
            <button type="button" className="pf-btn pf-btn-outline" onClick={load}>Erneut versuchen</button>
          </div>
        )}
        {!answers && !loadError && <p className="pf-loading">Lädt …</p>}

        {answers && (
          <main>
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
              <h2 id="pf-diet">Ernährungsweise</h2>
              <div className="ob-tiles" role="radiogroup" aria-labelledby="pf-diet">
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

            <section className="ob-section">
              <h2 id="pf-cook">Kochzeit pro Gericht</h2>
              <div className="chips" role="radiogroup" aria-labelledby="pf-cook">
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
                  <Chip key={g.value} label={g.label} selected={answers.goals.includes(g.value)} onClick={() => toggleIn('goals', g.value)} />
                ))}
              </div>
              <p className="ob-hint">Rezepte, die zu deinen Zielen passen, stehen weiter oben.</p>
            </section>

            <div className="pf-save">
              {saveError && <p className="ob-error" role="alert">{saveError}</p>}
              <button type="button" className="ob-cta" onClick={save} disabled={saving || !changed}>
                <span>{saving ? 'Wird gespeichert …' : 'Änderungen speichern'}</span>
                <span className="ob-cta-circle"><CheckIcon /></span>
              </button>
              {justSaved && <p className="ob-note" role="status">Gespeichert.</p>}
            </div>
          </main>
        )}

        <section className="ob-section">
          <h2>Rezepte</h2>
          <ul className="pf-links">
            <li><Link to="/swipe">Rezepte entdecken (Swipe)</Link></li>
            <li><Link to="/library">Bibliothek mit allen Rezepten</Link></li>
            <li><Link to="/library?filter=liked">Rezepte, die dir gefallen</Link></li>
            <li><Link to="/library?filter=cooked">Gekochte und bewertete Rezepte</Link></li>
          </ul>
        </section>

        <section className="ob-section pf-account">
          <h2>Konto</h2>
          <p className="pf-email">Angemeldet als <strong>{session?.user.email}</strong></p>
          <button type="button" className="pf-btn pf-btn-outline" onClick={signOut}>Abmelden</button>
          <button type="button" className="pf-btn pf-btn-danger" onClick={() => { setDeleteError(''); setConfirmOpen(true) }}>
            Konto löschen
          </button>
        </section>

        <p className="ob-note">Die App ersetzt keine Ernährungsberatung und gibt keine medizinischen Ratschläge.</p>
      </div>

      {confirmOpen && (
        <div className="pf-overlay" onClick={() => { if (!deleting) setConfirmOpen(false) }}>
          <div className="pf-dialog" role="alertdialog" aria-modal="true" aria-labelledby="pf-del-title" onClick={(e) => e.stopPropagation()}>
            <h2 id="pf-del-title">Konto wirklich löschen?</h2>
            <p>
              Dein Konto und alle deine Daten werden endgültig gelöscht: Profil, Vorlieben, Vorrat, Einkaufsliste, Auswahl und Bewertungen.
              Das lässt sich nicht rückgängig machen.
            </p>
            {deleteError && <p className="ob-error" role="alert">{deleteError}</p>}
            <button type="button" className="pf-btn pf-btn-danger-solid" onClick={deleteAccount} disabled={deleting}>
              {deleting ? 'Wird gelöscht …' : 'Endgültig löschen'}
            </button>
            <button type="button" className="pf-btn pf-btn-outline" onClick={() => setConfirmOpen(false)} disabled={deleting}>
              Abbrechen
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
