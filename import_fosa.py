import os
import pandas as pd
import django
import sys
import csv
from docx import Document

# Configuration Django
sys.path.append(os.path.dirname(__file__))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fosa.settings")
django.setup()

from fosaconsolider.models import StructureSante

# --- Mots-clés pour détection flexible ---
ALIASES = {
    "nom_etablissement": [
        "nom_fr", "nom_de_la_formation_sanitaire", "fosa", "structure", "nom_structure",
        "nom_de_la_structure", "formation_sanitaire", "etablissement", "nom_etablissement"
    ],
    "wilaya": ["wilaya", "nom_wilaya", "nom_de_la_wilaya"],
    "moughataa": ["moughataa", "nom_moughataa", "nom_de_la_moughataa"],
    "commune": ["commune", "nom_commune", "nom_de_la_commune"],
    "etat": [
        "etat", "fonctionnel", "fonctionnelle", "fonctionnalité",
        "fonctionnalite", "statut", "statut_operationnel"
    ],
    "type": ["type", "categorie", "typologie"]
}


def detect_col(mapping, col_name):
    """Retourne la clé principale correspondante à une colonne floue."""
    c = col_name.strip().lower().replace(" ", "_")
    for key, aliases in mapping.items():
        for alias in aliases:
            if alias in c:
                return key
    return None


# --- Importation CSV / Excel ---
def importer_tableur(path):
    print(f"📂 Import du fichier : {path}")
    try:
        # Détection automatique du séparateur CSV
        if path.endswith(".csv"):
            with open(path, "r", encoding="utf-8-sig") as f:
                sample = f.read(2048)
                try:
                    dialect = csv.Sniffer().sniff(sample)
                    sep = dialect.delimiter
                except Exception:
                    sep = ";" if ";" in sample else ","
            df = pd.read_csv(path, encoding="utf-8-sig", sep=sep, engine="python")
        else:
            df = pd.read_excel(path)

        # Nettoyage des colonnes
        df.columns = [
            str(c).strip().lower()
            .replace(" ", "_")
            .replace("-", "_")
            .replace(";", "_")
            .replace("\ufeff", "")
            for c in df.columns
        ]

        print(f"Colonnes détectées : {df.columns.tolist()}")

        for _, row in df.iterrows():
            data = row.to_dict()
            entry, meta = {}, {}

            for col, val in data.items():
                if pd.isna(val) or val == "":
                    continue
                key = detect_col(ALIASES, col)
                if key:
                    entry[key] = str(val).strip()
                else:
                    meta[col] = str(val).strip()

            # Déterminer le type (PS, CS, CH)
            nom = entry.get("nom_etablissement", "")
            if "type" not in entry and nom:
                nom_upper = nom.upper()
                if "PS" in nom_upper:
                    entry["type"] = "PS"
                elif "CS" in nom_upper:
                    entry["type"] = "CS"
                elif "CH" in nom_upper:
                    entry["type"] = "CH"

            if entry.get("nom_etablissement"):
                StructureSante.objects.create(
                    nom_etablissement=entry.get("nom_etablissement"),
                    wilaya=entry.get("wilaya"),
                    moughataa=entry.get("moughataa"),
                    commune=entry.get("commune"),
                    type=entry.get("type"),
                    etat=entry.get("etat"),
                    meta=meta
                )

        print(f"✅ Import terminé pour : {os.path.basename(path)}")

    except Exception as e:
        print(f"⚠️ Erreur lors du traitement de {path} : {e}")


# --- Importation Word (.docx) ---
def importer_docx(path):
    print(f"📄 Lecture du fichier Word : {path}")
    try:
        doc = Document(path)
        tables = [t for t in doc.tables if len(t.rows) > 1]
        if not tables:
            print(f"⚠️ Aucune table trouvée dans {path}")
            return

        for table in tables:
            headers = [
                c.text.strip().lower().replace(" ", "_").replace("-", "_")
                for c in table.rows[0].cells
            ]

            for row in table.rows[1:]:
                cells = [c.text.strip() for c in row.cells]
                data = dict(zip(headers, cells))
                entry, meta = {}, {}

                for col, val in data.items():
                    if not val:
                        continue
                    key = detect_col(ALIASES, col)
                    if key:
                        entry[key] = val.strip()
                    else:
                        meta[col] = val.strip()

                nom = entry.get("nom_etablissement")
                if not nom:
                    continue

                wilaya = entry.get("wilaya")
                moughataa = entry.get("moughataa")
                commune = entry.get("commune")
                etat = entry.get("etat")
                type_fosa = entry.get("type")

                if not type_fosa and nom:
                    n = nom.upper()
                    if "PS" in n:
                        type_fosa = "PS"
                    elif "CS" in n:
                        type_fosa = "CS"
                    elif "CH" in n:
                        type_fosa = "CH"

                StructureSante.objects.create(
                    nom_etablissement=nom,
                    wilaya=wilaya,
                    moughataa=moughataa,
                    commune=commune,
                    type=type_fosa,
                    etat=etat,
                    meta=meta
                )

        print(f"✅ Import Word terminé : {path}")

    except Exception as e:
        print(f"⚠️ Erreur lors du traitement du fichier Word : {e}")


# --- Fonction principale ---
def importer_tous_les_fichiers(dossier):
    fichiers = [
        f for f in os.listdir(dossier)
        if f.endswith((".xlsx", ".xls", ".csv", ".docx"))
    ]
    for f in fichiers:
        chemin = os.path.join(dossier, f)
        if f.endswith(".docx"):
            importer_docx(chemin)
        else:
            importer_tableur(chemin)


if __name__ == "__main__":
    dossier = "data_fosa"  # ton dossier contenant les fichiers
    importer_tous_les_fichiers(dossier)
