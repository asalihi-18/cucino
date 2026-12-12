import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api/backend.js'
import RecipeCard from '../components/RecipeCard.jsx'
import { TASTES } from '../lib/profileOptions.js'
import './Library.css'

const icon = (path, size = 16, width = 2.2) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={width}
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{path}</svg>
)
const Back = () => icon(<path d="M15 5l-7 7 7 7" />, 22, 2.4)
const Search = () => icon(<><circle cx="11" cy="11" r="7" /><path d="M20 20l-3.5-3.5" /></>, 18, 2)
const Heart = () => icon(<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" />, 14)
const Check = () => icon(<path d="M4 12.5l5 5L20 6.5" />, 14, 2.6)
const Sliders = () => icon(<><path d="M4 7h10M18 7h2M4 17h4M12 17h8" /><circle cx="16" cy="7" r="2" /><circle cx="10" cy="17" r="2" /></>, 16)

// Filter laut Konzept: Kochzeit, Ernährungsweise, Geschmacksrichtung, Gefällt mir, bereits gekocht
const TIMES = [15, 30, 45]
const DIET_FILTERS = [
  { value: 'vegetarisch', label: 'Vegetarisch', test: (r) => r.diet_type === 'vegetarisch' || r.diet_type === 'vegan' },
  { value: 'vegan', label: 'Vegan', test: (r) => r.diet_type === 'vegan' },
  { value: 'halal', label: 'Halal', test: (r) => r.is_halal },
]
const RATING_LABEL = {
  TASTY: 'Hat geschmeckt', TOO_COMPLEX: 'Zu aufwendig', BORING: 'Zu langweilig', NEVER_AGAIN: 'Nicht nochmal',
}

const normalize = (s) => s.toLocaleLowerCase('de-DE').trim()

function Tags({ recipe: r }) {
  if (!r.liked && !r.cooked) return null
  return (
    <div className="rc-tags">
      {r.liked && <span className="rc-tag"><Heart /> Gefällt mir</span>}
      {r.cooked && <span className="rc-tag"><Check /> Gekocht{r.rating ? ` · ${RATING_LABEL[r.rating]}` : ''}</span>}
    </div>
  )
}

// Bibliothek (Feature 9): alle Rezepte der App zum Stöbern, auch die vorgeschlagenen.
// Es fehlen nur Rezepte mit unverträglichen Zutaten oder unpassender Ernährungsweise (Backend).
// Suche und Filter: Kochzeit, Ernährungsweise, Geschmack, Gefällt mir, bereits gekocht.
// Aus dem Profil vorbelegt über /library?filter=liked bzw. /library?filter=cooked.
// Daten: GET /recipes/library, Auswahl: POST/DELETE /shopping/selection/{id}
export default function Library() {
  const navigate = useNavigate()
  const location = useLocation()
  const [params] = useSearchParams()
  const [recipes, setRecipes] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [selectError, setSelectError] = useState('')

  const [query, setQuery] = useState('')
  const [liked, setLiked] = useState(params.get('filter') === 'liked')
  const [cooked, setCooked] = useState(params.get('filter') === 'cooked')
  const [maxTime, setMaxTime] = useState(null)
  const [diet, setDiet] = useState(null)
  const [tastes, setTastes] = useState([])
  const [panelOpen, setPanelOpen] = useState(false)

  function load() {
    setLoadError('')
    api('/recipes/library')
      .then(setRecipes)
      .catch(() => setLoadError('Die Bibliothek konnte nicht geladen werden. Bitte prüfe deine Verbindung.'))
  }
  useEffect(load, [])

  function goBack() {
    if (location.key !== 'default') navigate(-1)
    else navigate('/profile')
  }

  async function toggleSelect(recipe) {
    const next = !recipe.selected
    const setSel = (value) => setRecipes((rs) => rs.map((r) => (r.id === recipe.id ? { ...r, selected: value } : r)))
    setSel(next)
    setSelectError('')
    try {
      await api(`/shopping/selection/${recipe.id}`, { method: next ? 'POST' : 'DELETE' })
    } catch {
      setSel(!next)
      setSelectError('Die Auswahl konnte nicht gespeichert werden. Bitte versuche es noch einmal.')
    }
  }

  function resetFilters() {
    setQuery(''); setLiked(false); setCooked(false); setMaxTime(null); setDiet(null); setTastes([])
  }
  const toggleTaste = (t) => setTastes((ts) => (ts.includes(t) ? ts.filter((x) => x !== t) : [...ts, t]))

  const backButton = <button type="button" className="lb-back" onClick={goBack}><Back /> Profil</button>

  if (loadError) {
    return (
      <div className="lb-page">
        {backButton}
        <h1 className="lb-title">Deine <em>Bibliothek</em></h1>
        <div className="lb-message"><p>{loadError}</p><button type="button" className="lb-link" onClick={load}>Nochmal versuchen</button></div>
      </div>
    )
  }
  if (!recipes) {
    return <div className="lb-page">{backButton}<p className="lb-loading">Bibliothek wird geladen …</p></div>
  }

  // Nur Ernährungs-Filter anbieten, die die Liste wirklich eingrenzen (bei "vegan" im Profil ist schon alles vegan)
  const diets = DIET_FILTERS.filter((d) => {
    const n = recipes.filter(d.test).length
    return d.value === diet || (n > 0 && n < recipes.length)
  })
  const dietTest = DIET_FILTERS.find((d) => d.value === diet)?.test
  const q = normalize(query)
  const shown = recipes.filter((r) =>
    (!q || normalize(r.title).includes(q))
    && (!liked || r.liked)
    && (!cooked || r.cooked)
    && (maxTime === null || r.cook_minutes <= maxTime)
    && (!dietTest || dietTest(r))
    && (tastes.length === 0 || tastes.includes(r.taste)))

  const panelCount = (maxTime !== null) + (diet !== null) + tastes.length
  const anyFilter = q || liked || cooked || panelCount > 0
  const selectedCount = recipes.filter((r) => r.selected).length

  return (
    <div className={`lb-page${selectedCount ? ' has-cta' : ''}`}>
      {backButton}
      <h1 className="lb-title">Deine <em>Bibliothek</em></h1>
      <p className="lb-sub">Alle Rezepte, die zu dir passen, zum Stöbern</p>

      <label className="lb-search">
        <Search />
        <input type="search" placeholder="Rezept suchen" value={query} onChange={(e) => setQuery(e.target.value)}
          aria-label="Rezept suchen" />
      </label>

      <div className="lb-chips">
        <button type="button" className={`lb-chip lb-chip-filter${panelOpen || panelCount ? ' active' : ''}`}
          aria-expanded={panelOpen} aria-controls="lb-panel" onClick={() => setPanelOpen((o) => !o)}>
          <Sliders /> Filter{panelCount > 0 && <span className="lb-chip-count">{panelCount}</span>}
        </button>
        <button type="button" className={`lb-chip${liked ? ' active' : ''}`} aria-pressed={liked} onClick={() => setLiked((v) => !v)}>
          <Heart /> Gefällt mir
        </button>
        <button type="button" className={`lb-chip${cooked ? ' active' : ''}`} aria-pressed={cooked} onClick={() => setCooked((v) => !v)}>
          <Check /> Bereits gekocht
        </button>
      </div>

      {panelOpen && (
        <div className="lb-panel" id="lb-panel">
          <p className="lb-panel-title">Kochzeit</p>
          <div className="lb-options">
            {TIMES.map((t) => (
              <button key={t} type="button" className={`lb-option${maxTime === t ? ' active' : ''}`} aria-pressed={maxTime === t}
                onClick={() => setMaxTime((m) => (m === t ? null : t))}>bis {t} min</button>
            ))}
          </div>

          {diets.length > 0 && (
            <>
              <p className="lb-panel-title">Ernährungsweise</p>
              <div className="lb-options">
                {diets.map((d) => (
                  <button key={d.value} type="button" className={`lb-option${diet === d.value ? ' active' : ''}`}
                    aria-pressed={diet === d.value} onClick={() => setDiet((v) => (v === d.value ? null : d.value))}>{d.label}</button>
                ))}
              </div>
            </>
          )}

          <p className="lb-panel-title">Geschmacksrichtung</p>
          <div className="lb-options">
            {TASTES.map((t) => (
              <button key={t} type="button" className={`lb-option${tastes.includes(t) ? ' active' : ''}`}
                aria-pressed={tastes.includes(t)} onClick={() => toggleTaste(t)}>{t}</button>
            ))}
          </div>
        </div>
      )}

      <div className="lb-result">
        <p aria-live="polite">
          {anyFilter
            ? `${shown.length} von ${recipes.length} Rezepten`
            : recipes.length === 1 ? '1 Rezept' : `${recipes.length} Rezepte`}
        </p>
        {anyFilter && <button type="button" className="lb-link" onClick={resetFilters}>Filter zurücksetzen</button>}
      </div>

      {selectError && <p className="lb-error" role="alert">{selectError}</p>}

      {shown.length === 0 ? (
        <div className="lb-empty">
          <h2>Nichts gefunden</h2>
          <p>
            {liked && !recipes.some((r) => r.liked)
              ? 'Noch kein Rezept gefällt dir. Wische unter „Entdecken“ nach rechts, dann erscheint es hier.'
              : cooked && !recipes.some((r) => r.cooked)
                ? 'Du hast noch kein Gericht als gekocht bewertet. Das geht im Rezept unter „Gericht gekocht“.'
                : 'Kein Rezept passt zu deiner Suche und den Filtern.'}
          </p>
          <button type="button" className="lb-link" onClick={resetFilters}>Filter zurücksetzen</button>
        </div>
      ) : (
        shown.map((r) => <RecipeCard key={r.id} recipe={r} onToggleSelect={toggleSelect} tags={<Tags recipe={r} />} />)
      )}

      {selectedCount > 0 && (
        <div className="lb-cta-wrap">
          <button type="button" className="lb-cta" onClick={() => navigate('/shopping')}>
            <span>Einkaufsliste ansehen</span>
            <span className="lb-cta-count" aria-label={`${selectedCount} ausgewählt`}>{selectedCount}</span>
          </button>
        </div>
      )}
    </div>
  )
}
