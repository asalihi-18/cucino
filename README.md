# cucino – Meal Companion

**„Was koche ich heute?“** cucino schlägt Rezepte vor, die zum eigenen Profil und zum Vorrat zu Hause passen, zeigt, ob die Mengen reichen, und erstellt eine Einkaufsliste mit genau dem, was fehlt. So wird Vorhandenes aufgebraucht und weniger weggeworfen.

Projekt im Software-Praktikum, Gruppe 12 (Sadykova/Salihi).

## Was die App kann

| Bereich | Funktionen |
|---|---|
| **Konto und Profil** | Registrieren, Anmelden, Fragebogen (Allergien, Ernährungsweise, Vorlieben, Haushaltsgröße, Kochzeit, Geschmack, Ziele), alles später änderbar, Konto löschen |
| **Swipen** | Rezepte nach rechts („Gefällt mir“) oder links wischen, die App lernt daraus den Geschmack |
| **Vorrat** | Lebensmittel nach Kategorien, Mengen per Plus/Minus, „Grundzutaten immer da“, Markierung „Bald verbrauchen“ |
| **Rezepte** | Passende Rezepte mit Mengenabgleich („4 von 6 Zutaten ausreichend“), Filter „Sofort kochbar“, Detailseite mit Status je Zutat |
| **Kochmodus** | Ein Schritt nach dem anderen in großer Schrift, Timer für die Zeiten im Rezept |
| **Einkaufsliste** | Nur die fehlenden Mengen aller gewählten Gerichte, nach Abteilungen sortiert, Gekauftes in den Vorrat legen |
| **Bewertung** | Nach dem Kochen bewerten, verbrauchte Zutaten auf Knopfdruck vom Vorrat abziehen |
| **Bibliothek** | Alle Rezepte, die zu Allergien und Ernährungsweise passen, mit Suche und Filtern |

## So entstehen die Vorschläge

1. **Harte Regeln:** Rezepte mit unverträglichen Zutaten oder unpassender Ernährungsweise werden nie angezeigt, auch nicht in der Bibliothek. Für die Vorschläge zählen zusätzlich „Das mag ich nicht“, Kochzeit und Geschmacksrichtung.
2. **Mengenabgleich:** Der Bedarf wird auf die Haushaltsgröße umgerechnet und mit dem Vorrat verglichen. Oben steht, was sofort kochbar ist oder wofür am wenigsten fehlt.
3. **Bald verbrauchen:** Jede markierte Zutat zählt so, als würde eine Zutat weniger fehlen, mit dem Ziel „Weniger wegwerfen“ doppelt.
4. **Persönliche Reihenfolge:** Bei gleich vielen fehlenden Zutaten entscheiden Lieblingszutaten, Swipes, Bewertungen und die Ziele „Günstiger essen“ und „Ausgewogener essen“.

„Günstig“ heißt: keine Zutat aus einer festen Liste teurer Zutaten. „Ausgewogen“ heißt: mindestens zwei Sorten Gemüse oder Obst, eine Eiweißquelle und eine Beilage. Beides sind einfache Faustregeln ([goals.py](backend/app/services/goals.py)). Die App ersetzt keine Ernährungsberatung.

## Technik

- **Frontend:** React 18, React Router, Vite
- **Backend:** Python, FastAPI
- **Datenbank, Anmeldung, Fotos:** Supabase (PostgreSQL). Durch Row Level Security sieht jede Person nur die eigenen Daten.

```
backend/
  app/routers/    Schnittstellen (API), eine Datei je Bereich
  app/services/   Logik ohne Datenbankzugriff, dadurch gut testbar
  tests/          automatische Tests
frontend/
  src/pages/      Seiten der App
  src/components/ gemeinsame Bausteine (Rezeptkarte, Tab-Leiste …)
  src/lib/        Hilfsfunktionen (Einheiten, Timer …)
database/         SQL-Dateien für Tabellen und Rezepte
docs/             Dokumente zum Projekt
```

## Tests

```bash
cd backend
.venv/bin/python -m pytest
```

Geprüft wird die Logik im Backend, z. B. Filterregeln, Mengenabgleich, Einkaufsliste und Bewertungen.

## Wer hat was gemacht

- **Nargiz Sadykova:** Login und Registrierung, Profil, Einkaufsliste
- **Agnesa Salihi:** Fragebogen, Swipen, Rezepte und Rezeptdetail, Vorrat, Kochmodus, Bewertung, Bibliothek
