from rest_framework import serializers
from .models import StructureSante

class StructureSanteSerializer(serializers.ModelSerializer):
    class Meta:
        model = StructureSante
        fields = '__all__'
