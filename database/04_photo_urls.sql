-- Trägt die Foto-Adressen in recipe.photo_url ein (Weg ohne Python).
-- Voraussetzung: Die Bilder 1.png … 100.png liegen im Storage-Bucket "recipe-photos"
-- (Dashboard → Storage → recipe-photos → Upload files).
--
-- VOR DEM AUSFÜHREN: ersetze peknxaztkzsxxeyrspiq unten durch deine Projekt-ID.
-- Sie steht in der Project URL: https://peknxaztkzsxxeyrspiq.supabase.co
do $$
declare
  base text := 'https://peknxaztkzsxxeyrspiq.supabase.co/storage/v1/object/public/recipe-photos/';
begin
  if base like '%PROJEKT-ID%' then
    raise exception 'Bitte zuerst peknxaztkzsxxeyrspiq durch die echte Projekt-ID ersetzen.';
  end if;
  update recipe set photo_url = base || id || '.png' where id between 1 and 100;
end $$;
