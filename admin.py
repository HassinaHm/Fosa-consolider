from django.contrib import admin


from .models import StructureSante

@admin.register(StructureSante)
class StructureSanteAdmin(admin.ModelAdmin):
    list_display = ('nom_etablissement', 'type', 'wilaya', 'moughataa', 'etat')
    search_fields = ('nom_etablissement', 'wilaya', 'moughataa', 'commune')
    list_filter = ('wilaya', 'moughataa', 'type')
