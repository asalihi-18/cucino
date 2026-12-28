import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api/backend.js'
import PantryUpdate from '../components/PantryUpdate.jsx'
import './Rating.css'

const icon = (path, size = 22, width = 2) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={width}
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{path}</svg>
)
const ICONS = {
  TASTY: icon(<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" />),
  TOO_COMPLEX: icon(<><circle cx="12" cy="12" r="8" /><path d="M12 8v4.5l3 2" /></>),
  BORING: icon(<><path d="M4 9h13l-3-3" /><path d="M20 15H7l3 3" /></>),
  NEVER_AGAIN: icon(<path d="M6 6l12 12M18 6L6 18" />),
}
const Back = () => icon(<path d="M15 5l-7 7 7 7" />, 22, 2.4)
const Check = ({ size = 18 }) => icon(<path d="M4 12.5l5 5L20 6.5" />, size, 2.6)
const Arrow = () => icon(<path d="M5 12h14M13 6l6 6-6 6" />, 18, 2.4)

// Die vier Optionen aus dem Konzept (Feature 8) mit der Erklärung, was danach passiert
const OPTIONS = [
  { value: 'TASTY', label: 'Hat geschmeckt', hint: 'Kommt öfter vor',
    effect: 'Weil es dir geschmeckt hat, schlägt die App ähnliche Gerichte künftig öfter vor.' },
  { value: 'TOO_COMPLEX', label: 'Zu aufwendig', hint: 'Einfachere Gerichte zuerst',
    effect: 'Die App schlägt dir künftig zuerst einfachere und schnellere Gerichte vor.' },
  { value: 'BORING', label: 'Zu langweilig', hint: 'Mehr Abwechslung',
    effect: 'Die App sorgt für mehr Abwechslung und zeigt Ähnliches seltener.' },
  { value: 'NEVER_AGAIN', label: 'Nicht nochmal', hint: 'Wird nicht mehr angezeigt',
    effect: 'Das Gericht und sehr ähnliche werden dir nicht mehr vorgeschlagen. In der Bibliothek findest du es weiterhin.' },
]

// Bewertung nach dem Kochen (Feature 8), erreichbar über "Gericht gekocht" im Rezeptdetail.
// Speichern: POST /ratings. Der Vorrat ändert sich dabei nicht automatisch, sondern nur über den Button
// "Vom Vorrat abziehen" (components/PantryUpdate.jsx) oder von Hand über "Zum Vorrat".
export default function Rating() {
  const { id } = useParams()
  const navigate = useNavigate()
  const location = useLocation()
  const [title, setTitle] = useState(location.state?.title ?? null)
  const [rating, setRating] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  // Titel kommt normalerweise vom Rezeptdetail mit; bei direktem Aufruf (z. B. Neuladen) nachladen
  useEffect(() => {
    if (title) return
    api(`/recipes/${id}`).then((r) => setTitle(r.title)).catch(() => setTitle(''))
  }, [id])

  function goBack() {
    if (location.key !== 'default') navigate(-1)
    else navigate(`/recipes/${id}`)
  }

  async function save(next) {
    setSaving(true)
    setError('')
    try {
      await api('/ratings', { method: 'POST', body: JSON.stringify({ recipe_id: Number(id), rating }) })
      next()
    } catch {
      setError('Deine Bewertung konnte nicht gespeichert werden. Bitte versuche es noch einmal.')
      setSaving(false)
    }
  }

  // Ist schon etwas gewählt, wird es vor dem Wechsel zum Vorrat gespeichert, damit nichts verloren geht
  function toPantry() {
    if (rating) save(() => navigate('/pantry', { replace: true }))
    else navigate('/pantry')
  }

  const chosen = OPTIONS.find((o) => o.value === rating)

  return (
    <div className="fb-page">
      <button type="button" className="fb-back" onClick={goBack}><Back /> Gericht gekocht</button>

      <div className="fb-hero">
        <span className="fb-circle fb-circle-light" aria-hidden="true" />
        <span className="fb-circle fb-circle-dark" aria-hidden="true" />
        <h1 className="fb-title">
          Wie war {title ? <em>{title}</em> : <em>dein Gericht</em>}?
        </h1>
      </div>

      <div className="fb-options" role="radiogroup" aria-label="Bewertung">
        {OPTIONS.map((o) => {
          const active = o.value === rating
          return (
            <button key={o.value} type="button" role="radio" aria-checked={active}
              className={`fb-option${active ? ' active' : ''}`} onClick={() => setRating(o.value)}>
              <span className="fb-icon">{ICONS[o.value]}</span>
              <span className="fb-label">{o.label}</span>
              <span className="fb-hint">{o.hint}</span>
            </button>
          )
        })}
      </div>

      {chosen && (
        <p className="fb-effect" aria-live="polite">
          <span className="fb-effect-check"><Check size={16} /></span>
          {chosen.effect}
        </p>
      )}
      {error && <p className="fb-error" role="alert">{error}</p>}

      <PantryUpdate recipeId={id}>
        <button type="button" className="fb-pantry-plain" onClick={toPantry} disabled={saving}>
          Zum Vorrat <Arrow />
        </button>
      </PantryUpdate>

      <div className="fb-cta-wrap">
        <button type="button" className="fb-cta" disabled={!rating || saving}
          onClick={() => save(() => navigate('/', { replace: true, state: { rated: title } }))}>
          <span>{saving ? 'Wird gespeichert …' : rating ? 'Speichern' : 'Bitte eine Bewertung wählen'}</span>
          <span className="fb-cta-check"><Check size={20} /></span>
        </button>
      </div>
    </div>
  )
}
