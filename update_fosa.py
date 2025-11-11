import os
import django

# Charger la config Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fosa.settings')
django.setup()

from fosaconsolider.models import StructureSante

# Liste des wilayas à supprimer
wilayas_cible = ["Nouakchott Nord"]

# Suppression (insensible à la casse)
deleted_count, _ = StructureSante.objects.filter(wilaya__in=wilayas_cible).delete()

print(f"✅ {deleted_count} structures supprimées.")


# # ✅ Mise à jour
# count = StructureSante.objects.filter(wilaya="Nouakchott-Ouest").update(etat="Fonctionnelle")

# print(f"✅ {count} structures mises à jour (wilaya = Nouakchott Ouest)")
