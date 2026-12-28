-- "Bald verbrauchen": Markierung für Lebensmittel im Vorrat.
-- Einmal im Supabase SQL Editor ausführen, wenn die Datenbank vor dieser Änderung angelegt wurde.
-- Vorhandene Daten bleiben unverändert, alle Lebensmittel sind danach zunächst nicht markiert.
alter table pantry_item add column if not exists use_soon boolean not null default false;

-- Damit die Schnittstelle (Data API) die neue Spalte sofort kennt
notify pgrst, 'reload schema';
