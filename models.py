from django.db import models

# Create your models here.

class StructureSante(models.Model):
    nom_etablissement = models.CharField(max_length=255,blank=True, null=True)
    type = models.CharField(max_length=50, blank=True, null=True)
    etat = models.CharField(max_length=100, blank=True, null=True)
    code = models.CharField(max_length=50, blank=True, null=True)
    wilaya = models.CharField(max_length=100, blank=True, null=True)
    moughataa = models.CharField(max_length=100, blank=True, null=True)
    commune = models.CharField(max_length=100, blank=True, null=True)
    meta = models.JSONField(blank=True, null=True)
    source_file = models.CharField(max_length=255, blank=True, null=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nom_etablissement
