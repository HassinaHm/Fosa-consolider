import os
import sys
import django
import pandas as pd

# --- Configuration du projet Django ---
sys.path.append(os.path.dirname(__file__))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fosa.settings")  # adapte si ton projet a un autre nom
django.setup()

from fosaconsolider.models import StructureSante

# --- Fonction d'export ---
def exporter_fosa_vers_excel():
    print("📤 Export des données de StructureSante en cours...")

    # Récupération de toutes les entrées
    structures = StructureSante.objects.all().values()

    if not structures.exists():
        print("⚠️ Aucune donnée trouvée dans la base.")
        return

    # Conversion en DataFrame pandas
    df = pd.DataFrame(list(structures))

    # Nettoyage optionnel : transformer le champ JSON 'meta' en texte
    if "meta" in df.columns:
        df["meta"] = df["meta"].apply(lambda x: str(x) if x else "")

    # ✅ Supprimer les fuseaux horaires des datetime
    if "last_updated" in df.columns:
        df["last_updated"] = pd.to_datetime(df["last_updated"], errors="coerce").dt.tz_localize(None)

    # Définir le chemin de sortie
    output_path = os.path.join(os.path.dirname(__file__), "export_fosa.xlsx")

    # Exporter vers Excel
    df.to_excel(output_path, index=False, engine="openpyxl")

    print(f"✅ Export terminé avec succès : {output_path}")


if __name__ == "__main__":
    exporter_fosa_vers_excel()
