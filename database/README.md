# Datenbank einrichten (Supabase)

## 1. Tabellen und Daten anlegen
Im Supabase-Dashboard unter **SQL Editor** nacheinander einfügen und mit **Run** ausführen:

1. `01_schema.sql` – 17 Tabellen, Auswahlwerte, Sicherheitsregeln (RLS), Profil-Trigger, Foto-Bucket
2. `02_seed_katalog.sql` – 8 Allergene, 9 Kategorien, 113 Zutaten mit Allergen-Zuordnung
3. `03_seed_rezepte.sql` – 100 Rezepte mit Zutaten (für 2 Portionen) und Zubereitungsschritten (Daten aus `meal_companion_rezepte-2.pdf`)

`05_bald_verbrauchen.sql` ist nur für Datenbanken nötig, die vor dem Feature „Bald verbrauchen“ angelegt wurden (ergänzt die Spalte `pantry_item.use_soon`). In `01_schema.sql` ist sie schon enthalten.

Reihenfolge einhalten und jede Datei nur einmal ausführen. Zum Neustart zuerst `00_reset.sql` ausführen (löscht alle Tabellen und Daten des Meal Companion, Nutzerkonten und Fotos im Storage bleiben), danach 01 bis 03 erneut.

## 2. Fotos hochladen und verknüpfen
**Weg A, ohne Python (empfohlen für den Einstieg):**
1. Dashboard → *Storage* → Bucket `recipe-photos` öffnen → *Upload files* → alle Bilder `1.png` bis `100.png` aus dem Ordner „Rezepte“ hineinziehen.
2. `04_photo_urls.sql` öffnen, `DEINE-PROJEKT-ID` durch die eigene Projekt-ID ersetzen (steht in der Project URL), im SQL Editor ausführen.
3. Im Table Editor prüfen: `recipe.photo_url` ist gefüllt. Die Adresse im Browser öffnen, das Foto muss erscheinen.

**Weg B, mit Python-Skript** (verkleinert die Bilder und trägt die URLs automatisch ein):
```
pip install requests pillow
export SUPABASE_URL="https://<projekt-id>.supabase.co"
export SUPABASE_SERVICE_ROLE_KEY="<geheimer Schlüssel>"
python upload_photos.py Rezepte
```
Der geheime Schlüssel steht im Dashboard unter *Project Settings → API Keys*. Er darf nie ins Frontend oder in Git.
Mit `--keep-png` bleiben die Originale erhalten, mit `--dry-run` wird nur angezeigt, was passieren würde.

Beide Wege nicht mischen: Weg B legt JPG-Dateien an, `04_photo_urls.sql` erwartet PNG.

## 3. Im Frontend verwenden
- Der `anon`-Schlüssel (nicht der service_role-Schlüssel) kommt ins React-Projekt.
- Rezepte, Zutaten und Allergene sind für alle lesbar. Profil, Vorrat, Einkauf und Swipes sieht jede Nutzerin nur für sich.
- Bei der Registrierung legt ein Trigger automatisch die Zeile in `profiles` an (`onboarding_done = false`).
- Das Backend sollte den `service_role`-Schlüssel nur serverseitig nutzen.

## Abweichungen vom Datenbankmodell im Konzept
- `ingredient.group_name` (zusätzlich): ordnet Zutaten den Fragebogen-Chips zu, z. B. „Pasta“ → Spaghetti, Penne …; „Käse“ → Feta, Mozzarella …
  Wählt die Nutzerin den Chip, schreibt das Backend einen Eintrag in `user_ingredient_pref` für jede Zutat der Gruppe.
- Die Zutat „Koriander“ ist zusätzlich im Katalog, weil der Fragebogen den Chip „Koriander“ kennt. Kein Rezept verwendet sie.
- `pantry_item.use_soon` (zusätzlich): Markierung „Bald verbrauchen“ im Vorrat.
- `unit_type` hat `g`, `ml`, `stk` wie im Modell.
- Rezepte 1–50 stammen aus der Rezepttabelle im Konzept, Rezepte 51–100 aus der zweiten Liste (ID = ursprüngliche ID + 50).
  Zutaten, Mengen, Schritte und Schwierigkeit kommen aus `meal_companion_rezepte-2.pdf`.
- Die Allergene aller 100 Rezepte ergeben sich aus den Zutaten und stimmen mit der Allergen-Spalte der PDF überein (automatisch geprüft).
