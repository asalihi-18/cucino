"""Lädt die Rezeptfotos (Rezepte/1.png … Rezepte/50.png) in Supabase Storage
und trägt die öffentliche URL in recipe.photo_url ein.

Vorbereitung (einmalig):
    pip install requests pillow
    export SUPABASE_URL="https://<projekt-id>.supabase.co"
    export SUPABASE_SERVICE_ROLE_KEY="<service_role-Schlüssel>"   # Dashboard → Project Settings → API
                                                                  # NIE ins Frontend oder in Git legen!
Aufruf:
    python upload_photos.py Rezepte            # verkleinert auf max. 900 px und lädt als JPG hoch
    python upload_photos.py Rezepte --keep-png # lädt die PNGs unverändert hoch
    python upload_photos.py Rezepte --dry-run  # zeigt nur, was passieren würde
"""
import argparse, io, os, sys
import requests
from PIL import Image

BUCKET = "recipe-photos"
RECIPE_IDS = range(1, 101)


def prepare(path, keep_png):
    """Gibt (Bytes, Dateiendung, Content-Type) zurück."""
    if keep_png:
        with open(path, "rb") as f:
            return f.read(), "png", "image/png"
    img = Image.open(path)
    img.thumbnail((900, 900))
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[-1])
        img = bg
    else:
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=82, optimize=True)
    return buf.getvalue(), "jpg", "image/jpeg"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", help="Ordner mit 1.png … 100.png")
    ap.add_argument("--keep-png", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    base = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
    if not a.dry_run and (not base or not key):
        sys.exit("Bitte SUPABASE_URL und SUPABASE_SERVICE_ROLE_KEY setzen.")

    # Alte Schlüssel (service_role) sind JWTs und gehen auch als Bearer-Token mit.
    # Neue "secret"-Schlüssel (sb_secret_...) gehören nur in den apikey-Header.
    headers = {"apikey": key}
    if key.startswith("eyJ"):
        headers["Authorization"] = f"Bearer {key}"
    missing, failed, done = [], [], 0
    for rid in RECIPE_IDS:
        src = os.path.join(a.folder, f"{rid}.png")
        if not os.path.isfile(src):
            missing.append(rid)
            continue
        data, ext, ctype = prepare(src, a.keep_png)
        name = f"{rid}.{ext}"
        public_url = f"{base}/storage/v1/object/public/{BUCKET}/{name}"
        if a.dry_run:
            print(f"[dry-run] {src} -> {name} ({len(data)//1024} KB) -> recipe {rid}")
            continue
        up = requests.post(f"{base}/storage/v1/object/{BUCKET}/{name}", data=data,
                           headers={**headers, "Content-Type": ctype, "x-upsert": "true"})
        if not up.ok:
            failed.append((rid, f"Upload {up.status_code}: {up.text[:120]}"))
            continue
        db = requests.patch(f"{base}/rest/v1/recipe?id=eq.{rid}", json={"photo_url": public_url},
                            headers={**headers, "Content-Type": "application/json", "Prefer": "return=minimal"})
        if not db.ok:
            failed.append((rid, f"photo_url {db.status_code}: {db.text[:120]}"))
            continue
        done += 1
        print(f"ok  {rid:>2}  {name}  {len(data)//1024} KB")

    print(f"\nFertig: {done} Fotos hochgeladen.")
    if missing: print("Datei fehlt für Rezept-ID:", ", ".join(map(str, missing)))
    if failed:
        print("Fehler:")
        for rid, msg in failed: print(f"  {rid}: {msg}")
        sys.exit(1)


if __name__ == "__main__":
    main()
