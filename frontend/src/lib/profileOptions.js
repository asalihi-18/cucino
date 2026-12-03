// Auswahlmöglichkeiten im Profil-Fragebogen. Werte = Werte in der Datenbank (siehe database/01_schema.sql).
// Auch für "Profil ändern" (Phase 9) gedacht.

// Namen aus der Tabelle allergen
export const ALLERGENS = ['Gluten', 'Laktose', 'Nüsse', 'Erdnüsse', 'Ei', 'Soja', 'Schalentiere', 'Sesam']

export const DIETS = [
  { value: 'alles', label: 'Alles' },
  { value: 'vegetarisch', label: 'Vegetarisch' },
  { value: 'vegan', label: 'Vegan' },
  { value: 'halal', label: 'Halal' },
]

// Gruppen aus ingredient.group_name
export const LIKES = ['Hähnchen', 'Reis', 'Tomaten', 'Kartoffeln', 'Pasta', 'Käse', 'Joghurt', 'Eier']
export const DISLIKES = ['Pilze', 'Oliven', 'Koriander', 'Fisch', 'Blumenkohl']

// null = "60+ min", also keine Obergrenze
export const COOK_TIMES = [
  { value: 15, label: '15 min' },
  { value: 30, label: '30 min' },
  { value: 45, label: '45 min' },
  { value: null, label: '60+ min' },
]

export const TASTES = ['herzhaft', 'süß', 'würzig', 'frisch', 'mild']

export const GOALS = [
  { value: 'günstiger', label: 'Günstiger essen' },
  { value: 'ausgewogen', label: 'Ausgewogener essen' },
  { value: 'weniger wegwerfen', label: 'Weniger wegwerfen' },
]

export const HOUSEHOLD_MIN = 1
export const HOUSEHOLD_MAX = 12
