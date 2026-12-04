import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api/backend.js'
import { decrease, defaultAmount, formatAmount, increase } from '../lib/units.js'
import './Pantry.css'

const SAVE_DELAY = 400 // ms: mehrere schnelle Klicks auf Plus/Minus werden zu einer Speicherung

const SearchIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
    <circle cx="11" cy="11" r="7" /><path d="M20 20l-3.5-3.5" />
  </svg>
)
const PlusIcon = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" aria-hidden="true">
    <path d="M12 5v14M5 12h14" />
  </svg>
)

const normalize = (s) => s.toLocaleLowerCase('de-DE').trim()

// Vorrat (Feature 4): Lebensmittel nach Kategorien, Suche, Menge per Plus/Minus, Schalter "Grundzutaten immer da".
// Keine Text- oder Spracheingabe für Mengen. Menge 0 entfernt das Lebensmittel.
// Daten: GET /pantry, speichern: PUT /pantry/{id} und PUT /pantry/staples
export default function Pantry() {
  const navigate = useNavigate()
  const [data, setData] = useState(null) // { staples_always_available, categories: [{ name, items }] }
  const [category, setCategory] = useState(null)
  const [query, setQuery] = useState('')
  const [recipeCount, setRecipeCount] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [saveError, setSaveError] = useState('')
  const pending = useRef({}) // noch nicht gespeicherte Mengen: { ingredientId: { timer, save } }
  const latest = useRef({}) // aktuelle Menge je Lebensmittel, damit schnelle Klicks hintereinander alle zählen

  function load() {
    setLoadError('')
    api('/pantry')
      .then((d) => {
        latest.current = {}
        setData(d)
        setCategory((c) => c ?? d.categories[0]?.name ?? null)
      })
      .catch(() => setLoadError('Dein Vorrat konnte nicht geladen werden. Bitte prüfe deine Verbindung.'))
  }

  useEffect(() => {
    load()
    api('/recipes/suggestions').then((s) => setRecipeCount(s.recipes.length)).catch(() => {})
    // Beim Verlassen der Seite noch offene Änderungen sofort speichern
    return () => { flushAll() }
  }, [])

  function flushAll() {
    const saves = Object.values(pending.current).map(({ timer, save }) => {
      clearTimeout(timer)
      return save()
    })
    pending.current = {}
    return Promise.allSettled(saves)
  }

  // compute bekommt die aktuelle Menge und gibt die neue zurück (z. B. increase)
  function changeAmount(item, compute) {
    const amount = compute(latest.current[item.id] ?? item.amount, item.unit)
    latest.current[item.id] = amount
    setData((d) => ({
      ...d,
      categories: d.categories.map((c) => ({
        ...c,
        items: c.items.map((i) => (i.id === item.id ? { ...i, amount } : i)),
      })),
    }))
    setSaveError('')
    const save = () =>
      api(`/pantry/${item.id}`, { method: 'PUT', body: JSON.stringify({ amount }) }).catch(() => {
        setSaveError('Eine Änderung konnte nicht gespeichert werden. Der gespeicherte Stand wurde neu geladen.')
        load()
      })
    clearTimeout(pending.current[item.id]?.timer)
    pending.current[item.id] = {
      save,
      timer: setTimeout(() => {
        delete pending.current[item.id]
        save()
      }, SAVE_DELAY),
    }
  }

  async function toggleStaples() {
    const enabled = !data.staples_always_available
    setData((d) => ({ ...d, staples_always_available: enabled }))
    try {
      await api('/pantry/staples', { method: 'PUT', body: JSON.stringify({ enabled }) })
    } catch {
      setData((d) => ({ ...d, staples_always_available: !enabled }))
      setSaveError('Der Schalter konnte nicht gespeichert werden. Bitte versuche es noch einmal.')
    }
  }

  async function goToRecipes() {
    await flushAll()
    navigate('/')
  }

  if (loadError) {
    return (
      <div className="pt-page">
        <h1 className="pt-title">Dein <em>Vorrat</em></h1>
        <div className="pt-message"><p>{loadError}</p><button type="button" className="pt-link" onClick={load}>Nochmal versuchen</button></div>
      </div>
    )
  }
  if (!data) return <div className="pt-page"><p className="pt-loading">Vorrat wird geladen …</p></div>

  // Grundzutaten ohne Menge, wenn "immer da" an ist
  const hideStaples = data.staples_always_available
  const visible = (i) => !(hideStaples && i.is_staple)
  const categories = data.categories.map((c) => ({ ...c, items: c.items.filter(visible) })).filter((c) => c.items.length)
  const allItems = categories.flatMap((c) => c.items)
  const staples = data.categories.flatMap((c) => c.items).filter((i) => i.is_staple)
  const selectedCount = allItems.filter((i) => i.amount > 0).length

  const q = normalize(query)
  const shown = q
    ? allItems.filter((i) => normalize(i.name).includes(q))
    : categories.find((c) => c.name === category)?.items ?? categories[0]?.items ?? []
  const activeCategory = q ? null : (categories.some((c) => c.name === category) ? category : categories[0]?.name)

  return (
    <div className="pt-page">
      <h1 className="pt-title">Dein <em>Vorrat</em></h1>
      <p className="pt-sub">{selectedCount === 1 ? '1 Lebensmittel ausgewählt' : `${selectedCount} Lebensmittel ausgewählt`}</p>

      <label className="pt-search">
        <SearchIcon />
        <input
          type="search"
          placeholder="Lebensmittel suchen"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label="Lebensmittel suchen"
        />
      </label>

      <div className="pt-chips" role="tablist" aria-label="Kategorien">
        {categories.map((c) => {
          const n = c.items.filter((i) => i.amount > 0).length
          const active = c.name === activeCategory
          return (
            <button key={c.name} type="button" role="tab" aria-selected={active}
              className={`pt-chip${active ? ' active' : ''}`}
              onClick={() => { setCategory(c.name); setQuery('') }}>
              {c.name}
              {n > 0 && <span className="pt-chip-count">{n}</span>}
            </button>
          )
        })}
      </div>

      {saveError && <p className="pt-error" role="alert">{saveError}</p>}

      {q && shown.length === 0 && <p className="pt-empty">Nichts gefunden für „{query.trim()}“.</p>}

      <div className="pt-grid">
        {shown.map((item) => {
          const inPantry = item.amount > 0
          return (
            <div key={item.id} className={`pt-item${inPantry ? ' in' : ''}`}>
              <div className="pt-item-head">
                <span className="pt-name">{item.name}</span>
                <span className="pt-letter" aria-hidden="true">{item.name.charAt(0).toUpperCase()}</span>
              </div>
              {inPantry ? (
                <div className="pt-stepper">
                  <button type="button" aria-label={`${item.name} weniger`} onClick={() => changeAmount(item, decrease)}>−</button>
                  <span aria-live="polite">{formatAmount(item.amount, item.unit)}</span>
                  <button type="button" aria-label={`${item.name} mehr`} onClick={() => changeAmount(item, increase)}>+</button>
                </div>
              ) : (
                <button type="button" className="pt-add" aria-label={`${item.name} hinzufügen`}
                  onClick={() => changeAmount(item, (_, unit) => defaultAmount(unit))}>
                  <PlusIcon /> Hinzufügen
                </button>
              )}
            </div>
          )
        })}
      </div>

      {staples.length > 0 && (
        <div className="pt-staples">
          <div>
            <p className="pt-staples-title">Grundzutaten immer da</p>
            <p className="pt-staples-list">{staples.map((s) => s.name).join(', ')}</p>
          </div>
          <button type="button" role="switch" aria-checked={hideStaples} aria-label="Grundzutaten immer da"
            className={`pt-switch${hideStaples ? ' on' : ''}`} onClick={toggleStaples}>
            <span />
          </button>
        </div>
      )}

      <div className="pt-cta-wrap">
        <button type="button" className="pt-cta" onClick={goToRecipes}>
          <span>Passende Rezepte ansehen</span>
          {recipeCount !== null && <span className="pt-cta-count">{recipeCount}</span>}
        </button>
      </div>
    </div>
  )
}
