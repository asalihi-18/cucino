import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api/backend.js'
import { formatAmount } from '../lib/units.js'
import './RecipeDetail.css'

const icon = (path, width = 2.6) => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={width}
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{path}</svg>
)
const Check = () => icon(<path d="M4 12.5l5 5L20 6.5" />)
const Plus = () => icon(<path d="M12 5v14M5 12h14" />)
const Cross = () => icon(<path d="M6 6l12 12M18 6L6 18" />)
const Play = () => icon(<path d="M7 5l12 7-12 7z" />)
const Back = () => (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7" /></svg>
)
const Arrow = () => (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" /></svg>
)

// Letztes Wort kursiv wie im Design ("Hähnchen-Spinat-Pfanne mit *Joghurtsauce*")
function Title({ text }) {
  const i = text.lastIndexOf(' ')
  if (i < 0) return <h1 className="rd-title"><em>{text}</em></h1>
  return <h1 className="rd-title">{text.slice(0, i + 1)}<em>{text.slice(i + 1)}</em></h1>
}

function StatusPill({ item }) {
  if (item.status === 'ausreichend') return <span className="rd-pill rd-pill-ok"><Check /> Ausreichend</span>
  if (item.status === 'teilweise') {
    return (
      <span className="rd-pill rd-pill-partial">
        <span className="rd-bang" aria-hidden="true">!</span> Teilweise · fehlt {formatAmount(item.missing, item.unit, { long: true })}
      </span>
    )
  }
  return <span className="rd-pill rd-pill-missing"><Cross /> Fehlt</span>
}

// Rezeptdetail (Feature 6): Foto, Kochzeit, Schwierigkeit, Portionen, Zutaten für die Haushaltsgröße
// mit Status je Zutat (Bedarf und Vorrat), Zubereitung in nummerierten Schritten, "Einkaufsliste ansehen"
// und "Gericht gekocht".
// Daten: GET /recipes/{id}, Auswahl: POST/DELETE /shopping/selection/{id}
// "Kochen starten" öffnet den Kochmodus (pages/Cook.jsx).
// "Gericht gekocht" unter der Zubereitung führt zur Bewertung (pages/Rating.jsx).
export default function RecipeDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const location = useLocation()
  const [recipe, setRecipe] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [saveError, setSaveError] = useState('')

  function load() {
    setLoadError('')
    api(`/recipes/${id}`)
      .then(setRecipe)
      .catch((e) => setLoadError(
        e.message === 'Rezept nicht gefunden'
          ? 'Dieses Rezept gibt es nicht.'
          : 'Das Rezept konnte nicht geladen werden. Bitte prüfe deine Verbindung.',
      ))
  }

  useEffect(() => {
    setRecipe(null)
    load()
    window.scrollTo(0, 0)
  }, [id])

  // Zurück dorthin, wo man herkam (Rezepte-Seite, später Bibliothek); bei direktem Aufruf zur Startseite
  function goBack() {
    if (location.key !== 'default') navigate(-1)
    else navigate('/')
  }

  async function toggleSelect() {
    const next = !recipe.selected
    setRecipe((r) => ({ ...r, selected: next }))
    setSaveError('')
    try {
      await api(`/shopping/selection/${recipe.id}`, { method: next ? 'POST' : 'DELETE' })
    } catch {
      setRecipe((r) => ({ ...r, selected: !next }))
      setSaveError('Die Auswahl konnte nicht gespeichert werden. Bitte versuche es noch einmal.')
    }
  }

  const backButton = (
    <button type="button" className="rd-back" onClick={goBack}><Back /> Rezepte</button>
  )

  if (loadError) {
    return (
      <div className="rd-page">
        {backButton}
        <div className="rd-message">
          <p>{loadError}</p>
          <button type="button" className="rd-link" onClick={load}>Nochmal versuchen</button>
        </div>
      </div>
    )
  }
  if (!recipe) return <div className="rd-page">{backButton}<p className="rd-loading">Rezept wird geladen …</p></div>

  const r = recipe
  const persons = r.servings === 1 ? '1 Person' : `${r.servings} Personen`

  return (
    <div className="rd-page">
      {backButton}

      <div className="rd-hero">
        {r.photo_url ? <img className="rd-photo-img" src={r.photo_url} alt={r.title} /> : <span className="rd-photo-empty">Rezeptfoto</span>}
        <ul className="rd-facts" aria-label="Eckdaten">
          <li>{r.cook_minutes} min</li>
          <li>{r.difficulty}</li>
          <li>{r.servings} {r.servings === 1 ? 'Portion' : 'Portionen'}</li>
        </ul>
      </div>

      <Title text={r.title} />

      <button type="button" className={`rd-select${r.selected ? ' on' : ''}`} aria-pressed={r.selected}
        onClick={toggleSelect}>
        {r.selected ? <><Check /> In deiner Auswahl</> : <><Plus /> Auswählen</>}
      </button>
      {saveError && <p className="rd-error" role="alert">{saveError}</p>}

      <h2 className="rd-heading">Zutaten für {persons}</h2>
      {r.ingredients.length > 0 && (
        <ul className="rd-ingredients">
          {r.ingredients.map((i) => (
            <li key={i.id}>
              <div className="rd-ing-head">
                <span className="rd-ing-name">{i.name}</span>
                <StatusPill item={i} />
              </div>
              <p className="rd-ing-amounts">
                Bedarf {formatAmount(i.need, i.unit, { long: true })} · du hast {formatAmount(i.have, i.unit, { long: true })}
              </p>
            </li>
          ))}
        </ul>
      )}
      {r.staples.length > 0 && <p className="rd-staples">Immer vorhanden: {r.staples.join(', ')}</p>}

      <h2 className="rd-heading">Zubereitung</h2>
      {r.steps.length > 0 && (
        <button type="button" className="rd-start" onClick={() => navigate(`/recipes/${r.id}/cook`)}>
          <Play /> Kochen starten
        </button>
      )}
      <ol className="rd-steps">
        {r.steps.map((text, n) => (
          <li key={n}><span className="rd-step-no" aria-hidden="true">{n + 1}</span><p>{text}</p></li>
        ))}
      </ol>

      <button type="button" className="rd-cooked"
        onClick={() => navigate(`/recipes/${r.id}/cooked`, { state: { title: r.title } })}>
        <Check /> Gericht gekocht
      </button>

      <div className="rd-cta-wrap">
        <button type="button" className="rd-cta" onClick={() => navigate('/shopping')}>
          <span>Einkaufsliste ansehen</span>
          <span className="rd-cta-arrow"><Arrow /></span>
        </button>
      </div>
    </div>
  )
}
