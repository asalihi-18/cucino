import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api/backend.js'
import './Swipe.css'

const COUNT = 10        // so viele Karten pro Runde (Konzept: "Es genügen etwa 10 Karten")
const THRESHOLD = 100   // ab so vielen Pixeln zur Seite zählt das Wischen
const FLY_MS = 280      // Dauer der Animation, wenn die Karte hinausfliegt

const HeartIcon = ({ size = 26 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" />
  </svg>
)
const CrossIcon = () => (
  <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
    <path d="M6 6l12 12M18 6L6 18" />
  </svg>
)
const ArrowIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M5 12h14M13 6l6 6-6 6" />
  </svg>
)

// "Spinat-Omelett mit Paprika" -> "Spinat-Omelett" + kursiv "mit Paprika" (wie im Design)
function splitTitle(title) {
  const i = title.indexOf(' mit ')
  return i > 0 ? [title.slice(0, i + 1), title.slice(i + 1)] : [title, '']
}

function RecipeSwipeCard({ card }) {
  const [main, accent] = splitTitle(card.title)
  return (
    <>
      {/* Das ganze Foto ist sichtbar. Hochformat-Fotos füllen die Ränder mit einer weichgezeichneten Kopie. */}
      <div className="sw-photo">
        {card.photo_url ? (
          <>
            <img className="sw-photo-fill" src={card.photo_url} alt="" draggable="false" />
            <img className="sw-photo-img" src={card.photo_url} alt="" draggable="false" />
          </>
        ) : (
          <span className="sw-photo-empty">Rezeptfoto</span>
        )}
        <span className="sw-taste">{card.taste}</span>
      </div>
      <div className="sw-body">
        <span className="sw-circle sw-circle-light" />
        <span className="sw-circle sw-circle-dark" />
        <h2 className="sw-card-title">{main}{accent && <em>{accent}</em>}</h2>
        <div className="sw-tags">
          <span>{card.cook_minutes} min</span>
          <span>{card.difficulty}</span>
          <span>{card.servings} {card.servings === 1 ? 'Portion' : 'Portionen'}</span>
        </div>
      </div>
    </>
  )
}

// Rezepte kennenlernen per Swipe (Feature 3).
// Nach rechts = gefällt, nach links = gefällt nicht. Alternativ Herz- und X-Button oder Pfeiltasten.
// Das Backend liefert nur Rezepte, die zu Ernährungsweise, Allergien, "mag ich nicht" und Kochzeit passen.
export default function Swipe() {
  const navigate = useNavigate()
  const [cards, setCards] = useState(null) // null = lädt
  const [index, setIndex] = useState(0)
  const [likes, setLikes] = useState(0)
  const [loadError, setLoadError] = useState('')
  const [saveError, setSaveError] = useState('')
  const [drag, setDrag] = useState({ x: 0, y: 0, active: false })
  const [leaving, setLeaving] = useState(null) // 'left' | 'right'
  const start = useRef(null)

  const load = useCallback(() => {
    setCards(null)
    setLoadError('')
    api(`/swipe/next?count=${COUNT}`)
      .then((data) => {
        setCards(data)
        setIndex(0)
        setLikes(0)
      })
      .catch(() => setLoadError('Die Rezepte konnten nicht geladen werden.'))
  }, [])

  useEffect(load, [load])

  const card = cards?.[index]
  const next = cards?.[index + 1]
  const finished = cards && index >= cards.length

  const decide = useCallback(
    (liked) => {
      if (!card || leaving) return
      setLeaving(liked ? 'right' : 'left')
      if (liked) setLikes((n) => n + 1)
      api('/swipe', { method: 'POST', body: JSON.stringify({ recipe_id: card.id, liked }) })
        .then(() => setSaveError(''))
        .catch(() => setSaveError('Deine letzte Auswahl konnte nicht gespeichert werden.'))
      setTimeout(() => {
        setIndex((i) => i + 1)
        setLeaving(null)
        setDrag({ x: 0, y: 0, active: false })
      }, FLY_MS)
    },
    [card, leaving],
  )

  // Pfeiltasten: rechts = gefällt, links = gefällt nicht
  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'ArrowRight') decide(true)
      if (e.key === 'ArrowLeft') decide(false)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [decide])

  // Wischen mit Finger oder Maus
  function onPointerDown(e) {
    if (leaving) return
    e.currentTarget.setPointerCapture(e.pointerId)
    start.current = { x: e.clientX, y: e.clientY }
    setDrag({ x: 0, y: 0, active: true })
  }
  function onPointerMove(e) {
    if (!start.current) return
    setDrag({ x: e.clientX - start.current.x, y: e.clientY - start.current.y, active: true })
  }
  function onPointerUp() {
    if (!start.current) return
    start.current = null
    if (drag.x > THRESHOLD) decide(true)
    else if (drag.x < -THRESHOLD) decide(false)
    else setDrag({ x: 0, y: 0, active: false })
  }

  let transform = `translate(${drag.x}px, ${drag.y * 0.3}px) rotate(${drag.x / 18}deg)`
  if (leaving === 'right') transform = 'translate(140%, -20px) rotate(22deg)'
  if (leaving === 'left') transform = 'translate(-140%, -20px) rotate(-22deg)'
  const likeOpacity = leaving === 'right' ? 1 : Math.max(0, Math.min(drag.x / THRESHOLD, 1))
  const nopeOpacity = leaving === 'left' ? 1 : Math.max(0, Math.min(-drag.x / THRESHOLD, 1))

  const total = cards?.length ?? 0

  return (
    <div className="sw-page">
      <div className="sw-container">
        <div className="sw-top">
          <button type="button" className="sw-skip" onClick={() => navigate('/', { replace: true })}>
            {finished || total === 0 ? 'Zu deinen Rezepten' : 'Überspringen'}
          </button>
        </div>

        {/* Laden / Fehler */}
        {!cards && !loadError && <p className="sw-status">Rezepte werden geladen …</p>}
        {loadError && (
          <div className="sw-end">
            <h1 className="sw-title">Hoppla</h1>
            <p className="sw-sub">{loadError} Bitte prüfe deine Verbindung.</p>
            <button type="button" className="sw-cta" onClick={load}>
              <span>Nochmal versuchen</span><span className="sw-cta-circle"><ArrowIcon /></span>
            </button>
          </div>
        )}

        {/* Keine passenden Rezepte (mehr) */}
        {cards && total === 0 && (
          <div className="sw-end">
            <h1 className="sw-title">Alles <em>entdeckt</em></h1>
            <p className="sw-sub">
              Du hast schon alle Rezepte gesehen, die zu deinem Profil passen. Neue Rezepte findest du später wieder hier.
            </p>
            <button type="button" className="sw-cta" onClick={() => navigate('/', { replace: true })}>
              <span>Zu deinen Rezepten</span><span className="sw-cta-circle"><ArrowIcon /></span>
            </button>
          </div>
        )}

        {/* Runde fertig */}
        {finished && total > 0 && (
          <div className="sw-end">
            <div className="sw-end-icon"><HeartIcon size={34} /></div>
            <h1 className="sw-title">Gut <em>gemacht</em></h1>
            <p className="sw-sub">
              {likes === 0
                ? `Du hast ${total} Rezepte angesehen. Wir zeigen dir künftig weniger Ähnliches.`
                : `${likes} von ${total} Rezepten gefallen dir. Deine Vorschläge passen sich jetzt daran an.`}
            </p>
            <button type="button" className="sw-cta" onClick={() => navigate('/', { replace: true })}>
              <span>Zu deinen Rezepten</span><span className="sw-cta-circle"><ArrowIcon /></span>
            </button>
            <button type="button" className="sw-link" onClick={load}>Weitere Rezepte entdecken</button>
          </div>
        )}

        {/* Karten */}
        {card && (
          <>
            <h1 className="sw-title">Entdecke <em>Rezepte</em></h1>
            <p className="sw-sub">Wische nach rechts, wenn dir ein Gericht gefällt, nach links, wenn nicht.</p>

            <div className="sw-progress" aria-hidden="true">
              {cards.map((c, i) => <span key={c.id} className={i <= index ? 'done' : ''} />)}
            </div>
            <p className="sw-count" aria-live="polite">{index + 1} von {total} Rezepten</p>

            <div className="sw-stack">
              {next && <div className="sw-card sw-card-back" aria-hidden="true"><RecipeSwipeCard card={next} /></div>}
              <div
                key={card.id}
                className={`sw-card sw-card-top${drag.active ? ' dragging' : ''}`}
                style={{ transform }}
                role="group"
                aria-label={`${card.title}, ${card.cook_minutes} Minuten`}
                onPointerDown={onPointerDown}
                onPointerMove={onPointerMove}
                onPointerUp={onPointerUp}
                onPointerCancel={onPointerUp}
              >
                <span className="sw-stamp sw-stamp-like" style={{ opacity: likeOpacity }}>Gefällt mir</span>
                <span className="sw-stamp sw-stamp-nope" style={{ opacity: nopeOpacity }}>Nicht für mich</span>
                <RecipeSwipeCard card={card} />
              </div>
            </div>

            <div className="sw-actions">
              <div className="sw-action">
                <button type="button" className="sw-btn sw-btn-nope" aria-label="Nicht für mich" onClick={() => decide(false)}>
                  <CrossIcon />
                </button>
                <span>Nicht für mich</span>
              </div>
              <div className="sw-action">
                <button type="button" className="sw-btn sw-btn-like" aria-label="Gefällt mir" onClick={() => decide(true)}>
                  <HeartIcon />
                </button>
                <span>Gefällt mir</span>
              </div>
            </div>

            {saveError && <p className="sw-error" role="alert">{saveError}</p>}
          </>
        )}

        <p className="sw-note">Du findest das Wischen jederzeit unter „Rezepte“ → „Entdecken“.</p>
      </div>
    </div>
  )
}
