import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../api/backend.js'
import RecipeCard from '../components/RecipeCard.jsx'
import './Recipes.css'

const HeartIcon = () => (
  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" />
  </svg>
)

// Startseite der App (Feature 5): alle Rezepte, die zum Profil passen, mit Mengenabgleich gegen den Vorrat.
// Reiter "Alle" und "Sofort kochbar". Gewählte Rezepte landen über den Button unten in der Einkaufsliste.
// Daten: GET /recipes/suggestions, Auswahl: POST/DELETE /shopping/selection/{id}
export default function Recipes() {
  const navigate = useNavigate()
  const location = useLocation()
  const rated = location.state?.rated // Titel des gerade bewerteten Gerichts (von pages/Rating.jsx)
  const [data, setData] = useState(null) // { pantry_empty, recipes }
  const [tab, setTab] = useState('all')
  const [error, setError] = useState('')
  const [selectError, setSelectError] = useState('')

  function load() {
    setError('')
    api('/recipes/suggestions')
      .then(setData)
      .catch(() => setError('Die Rezepte konnten nicht geladen werden. Bitte prüfe deine Verbindung.'))
  }
  useEffect(load, [])

  function setSelected(id, selected) {
    setData((d) => ({ ...d, recipes: d.recipes.map((r) => (r.id === id ? { ...r, selected } : r)) }))
  }

  async function toggleSelect(recipe) {
    const next = !recipe.selected
    setSelected(recipe.id, next) // sofort anzeigen, bei Fehler zurücknehmen
    setSelectError('')
    try {
      await api(`/shopping/selection/${recipe.id}`, { method: next ? 'POST' : 'DELETE' })
    } catch {
      setSelected(recipe.id, !next)
      setSelectError('Die Auswahl konnte nicht gespeichert werden. Bitte versuche es noch einmal.')
    }
  }

  const recipes = data?.recipes ?? []
  const cookable = recipes.filter((r) => r.cookable)
  const shown = tab === 'all' ? recipes : cookable
  const selectedCount = recipes.filter((r) => r.selected).length

  return (
    <div className={`rz-page${selectedCount ? ' has-cta' : ''}`}>
      <header>
        <h1 className="rz-title">Deine <em>Rezepte</em></h1>
        <div className="rz-subrow">
          <p>Passend zu deinem Vorrat und Profil</p>
          <Link to="/swipe" className="rz-discover"><HeartIcon /> Entdecken</Link>
        </div>
      </header>

      {rated !== undefined && (
        <p className="rz-hint rz-thanks" role="status">
          Danke! Deine Bewertung{rated ? <> für <strong>{rated}</strong></> : ''} ist gespeichert, die Vorschläge sind angepasst.
        </p>
      )}

      {error && (
        <div className="rz-message">
          <p>{error}</p>
          <button type="button" className="rz-link" onClick={load}>Nochmal versuchen</button>
        </div>
      )}
      {!data && !error && <p className="rz-loading">Rezepte werden geladen …</p>}

      {data && (
        <>
          <div className="rz-toggle" role="tablist" aria-label="Rezepte filtern">
            <button type="button" role="tab" aria-selected={tab === 'all'} className={tab === 'all' ? 'active' : ''}
              onClick={() => setTab('all')}>
              Alle {recipes.length}
            </button>
            <button type="button" role="tab" aria-selected={tab === 'cookable'} className={tab === 'cookable' ? 'active' : ''}
              onClick={() => setTab('cookable')}>
              Sofort kochbar {cookable.length}
            </button>
          </div>

          {data.pantry_empty && recipes.length > 0 && (
            <div className="rz-hint">
              <p>Dein Vorrat ist noch leer. Trag ein, was du zu Hause hast, dann siehst du, was du sofort kochen kannst.</p>
              <Link to="/pantry" className="rz-link">Zum Vorrat</Link>
            </div>
          )}

          {selectError && <p className="rz-error" role="alert">{selectError}</p>}

          {recipes.length === 0 && (
            <div className="rz-empty">
              <h2>Keine passenden Rezepte</h2>
              <p>Mit deinem Profil passt gerade kein Rezept. Vielleicht ist die Kochzeit sehr knapp gewählt?</p>
              <Link to="/profile" className="rz-link">Profil ansehen</Link>
            </div>
          )}
          {recipes.length > 0 && tab === 'cookable' && cookable.length === 0 && (
            <div className="rz-empty">
              <h2>Noch nichts sofort kochbar</h2>
              <p>Für kein Rezept reicht dein Vorrat schon ganz. Unter „Alle“ siehst du, was am wenigsten fehlt.</p>
              <Link to="/pantry" className="rz-link">Vorrat ergänzen</Link>
            </div>
          )}

          <div role="tabpanel">
            {shown.map((r) => <RecipeCard key={r.id} recipe={r} onToggleSelect={toggleSelect} />)}
          </div>
        </>
      )}

      {selectedCount > 0 && (
        <div className="rz-cta-wrap">
          <button type="button" className="rz-cta" onClick={() => navigate('/shopping')}>
            <span>Einkaufsliste erstellen</span>
            <span className="rz-cta-count" aria-label={`${selectedCount} Rezepte ausgewählt`}>{selectedCount}</span>
          </button>
        </div>
      )}
    </div>
  )
}
