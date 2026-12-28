import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api/backend.js'
import { playAlarm, unlockAlarm } from '../lib/alarm.js'
import { findTimers, formatClock } from '../lib/timers.js'
import { formatAmount } from '../lib/units.js'
import './Cook.css'

const icon = (path, size = 20) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.3"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{path}</svg>
)
const Close = () => icon(<path d="M6 6l12 12M18 6L6 18" />, 22)
const Check = () => icon(<path d="M4 12.5l5 5L20 6.5" />, 18)
const Clock = () => icon(<><circle cx="12" cy="12" r="8.5" /><path d="M12 7.5V12l3 2" /></>)
const Chevron = () => icon(<path d="M6 9l6 6 6-6" />, 18)

// Bildschirm anlassen, solange der Kochmodus offen ist. Kann der Browser das nicht, passiert nichts.
function useWakeLock() {
  useEffect(() => {
    let lock = null
    let closed = false
    async function request() {
      if (!navigator.wakeLock || document.visibilityState !== 'visible') return
      try {
        const next = await navigator.wakeLock.request('screen')
        if (closed) next.release().catch(() => {})
        else lock = next
      } catch { /* z. B. Energiesparmodus */ }
    }
    request()
    // Beim Wechsel in eine andere App gibt der Browser die Sperre frei, danach neu anfordern
    document.addEventListener('visibilitychange', request)
    return () => {
      closed = true
      document.removeEventListener('visibilitychange', request)
      lock?.release().catch(() => {})
    }
  }, [])
}

// Timer laufen beim Blättern weiter. Gespeichert wird die Uhrzeit des Endes (endsAt), nicht ein Zähler:
// So stimmt die Zeit auch, wenn der Browser die Seite im Hintergrund ausbremst.
// timers: { "Schritt-Minuten": { step, minutes, endsAt } | { ..., left } (angehalten) | { ..., done: true } }
function useTimers() {
  const [timers, setTimers] = useState({})
  const [now, setNow] = useState(Date.now())
  const running = Object.values(timers).some((t) => t.endsAt)

  useEffect(() => {
    if (!running) return undefined
    const tick = setInterval(() => setNow(Date.now()), 250)
    return () => clearInterval(tick)
  }, [running])

  useEffect(() => {
    const finished = Object.entries(timers).filter(([, t]) => t.endsAt && t.endsAt <= now)
    if (!finished.length) return
    setTimers((all) => ({
      ...all,
      ...Object.fromEntries(finished.map(([key, { step, minutes }]) => [key, { step, minutes, done: true }])),
    }))
    playAlarm()
  }, [now, timers])

  const set = (key, timer) => setTimers((all) => ({ ...all, [key]: timer }))
  const secondsLeft = (t) => Math.max(0, Math.ceil((t.endsAt ? t.endsAt - now : t.left) / 1000))

  function start(key, step, minutes, ms = minutes * 60_000) {
    unlockAlarm()
    setNow(Date.now())
    set(key, { step, minutes, endsAt: Date.now() + ms })
  }
  function pause(key) {
    const { step, minutes, endsAt } = timers[key]
    set(key, { step, minutes, left: Math.max(0, endsAt - Date.now()) })
  }
  function remove(key) {
    setTimers(({ [key]: _, ...rest }) => rest)
  }
  return { timers, running, secondsLeft, start, pause, remove }
}

// Kochmodus: ein Schritt nach dem anderen in großer Schrift, Timer für die Zeiten im Text, Zutaten zum Aufklappen.
// Aufruf über "Kochen starten" im Rezeptdetail. Der letzte Schritt führt mit "Gericht gekocht" zur Bewertung.
// Daten: GET /recipes/{id}
export default function Cook() {
  const { id } = useParams()
  const navigate = useNavigate()
  const location = useLocation()
  const [recipe, setRecipe] = useState(null)
  const [error, setError] = useState(false)
  const [step, setStep] = useState(0)
  const [showIngredients, setShowIngredients] = useState(false)
  const { timers, running, secondsLeft, start, pause, remove } = useTimers()
  const stepRef = useRef(null)
  useWakeLock()

  function load() {
    setError(false)
    api(`/recipes/${id}`).then(setRecipe).catch(() => setError(true))
  }
  useEffect(load, [id])

  function goTo(n) {
    setStep(n)
    window.scrollTo(0, 0)
    stepRef.current?.focus({ preventScroll: true }) // Vorlesehilfen lesen den neuen Schritt vor
  }

  function close() {
    if (running && !window.confirm('Ein Timer läuft noch. Kochmodus trotzdem beenden?')) return
    if (location.key !== 'default') navigate(-1)
    else navigate(`/recipes/${id}`, { replace: true })
  }

  const closeButton = (
    <button type="button" className="ck-close" onClick={close} aria-label="Kochmodus beenden"><Close /></button>
  )

  if (error || !recipe || recipe.steps.length === 0) {
    return (
      <div className="ck-page">
        <header className="ck-head">{closeButton}</header>
        {error ? (
          <div className="ck-message">
            <p>Das Rezept konnte nicht geladen werden. Bitte prüfe deine Verbindung.</p>
            <button type="button" className="ck-link" onClick={load}>Nochmal versuchen</button>
          </div>
        ) : (
          <p className="ck-loading">{recipe ? 'Für dieses Rezept gibt es keine Schritte.' : 'Rezept wird geladen …'}</p>
        )}
      </div>
    )
  }

  const { steps } = recipe
  const isLast = step === steps.length - 1
  const others = Object.entries(timers).filter(([, t]) => t.step !== step)

  return (
    <div className="ck-page">
      <header className="ck-head">
        {closeButton}
        <p className="ck-count">Schritt {step + 1} von {steps.length}</p>
      </header>
      <div className="ck-progress" aria-hidden="true">
        {steps.map((_, n) => <span key={n} className={n <= step ? 'on' : ''} />)}
      </div>
      <h1 className="ck-title">{recipe.title}</h1>

      {/* Timer aus anderen Schritten: antippen führt zum Schritt */}
      {others.map(([key, t]) => (
        <button key={key} type="button" className={`ck-other${t.done ? ' done' : ''}`} onClick={() => goTo(t.step)}>
          <Clock />
          <span>Schritt {t.step + 1}</span>
          <strong>{t.done ? 'Zeit ist um' : `${formatClock(secondsLeft(t))}${t.endsAt ? '' : ' angehalten'}`}</strong>
        </button>
      ))}
      <p className="ck-sr" role="alert">
        {Object.values(timers).filter((t) => t.done).map((t) => `Timer für Schritt ${t.step + 1} ist fertig. `)}
      </p>

      <p className="ck-step" ref={stepRef} tabIndex={-1}>{steps[step]}</p>

      {findTimers(steps[step]).map(({ minutes, max }) => {
        const key = `${step}-${minutes}`
        const t = timers[key]
        if (!t) {
          return (
            <div key={key} className="ck-timer">
              <button type="button" className="ck-timer-start" onClick={() => start(key, step, minutes)}>
                <Clock /> Timer {minutes} min starten
              </button>
              {max && <p>Im Rezept stehen {minutes} bis {max} Minuten. Der Timer klingelt nach {minutes}, dann kannst du nachsehen.</p>}
            </div>
          )
        }
        return (
          <div key={key} className={`ck-timer active${t.done ? ' done' : ''}`}>
            <p className="ck-time" role="timer">{t.done ? 'Zeit ist um' : formatClock(secondsLeft(t))}</p>
            <div className="ck-timer-actions">
              {t.endsAt && <button type="button" onClick={() => pause(key)}>Anhalten</button>}
              {t.left !== undefined && <button type="button" onClick={() => start(key, step, minutes, t.left)}>Weiterlaufen</button>}
              {t.done && <button type="button" onClick={() => start(key, step, 1)}>Noch 1 min</button>}
              <button type="button" onClick={() => remove(key)}>{t.done ? 'OK' : 'Abbrechen'}</button>
            </div>
          </div>
        )
      })}

      <button type="button" className="ck-toggle" aria-expanded={showIngredients}
        onClick={() => setShowIngredients((s) => !s)}>
        {showIngredients ? 'Zutaten ausblenden' : 'Zutaten anzeigen'} <Chevron />
      </button>
      {showIngredients && (
        <div className="ck-ingredients">
          <ul>
            {recipe.ingredients.map((i) => (
              <li key={i.id}><span>{i.name}</span><strong>{formatAmount(i.need, i.unit, { long: true })}</strong></li>
            ))}
          </ul>
          {recipe.staples.length > 0 && <p>Dazu: {recipe.staples.join(', ')}</p>}
        </div>
      )}

      <nav className="ck-nav" aria-label="Schritte">
        <button type="button" className="ck-back" disabled={step === 0} onClick={() => goTo(step - 1)}>Zurück</button>
        {isLast ? (
          <button type="button" className="ck-next"
            onClick={() => navigate(`/recipes/${id}/cooked`, { replace: true, state: { title: recipe.title } })}>
            <Check /> Gericht gekocht
          </button>
        ) : (
          <button type="button" className="ck-next" onClick={() => goTo(step + 1)}>Weiter</button>
        )}
      </nav>
    </div>
  )
}
