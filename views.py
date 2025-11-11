from django.shortcuts import render
from fosaconsolider.models import StructureSante
# Create your views here.

from rest_framework import viewsets, filters
from .serializers import StructureSanteSerializer

def tableau_structures(request):
    data = StructureSante.objects.all().order_by('wilaya', 'moughataa')
    return render(request, 'structures.html', {'structures': data})


class StructureSanteViewSet(viewsets.ModelViewSet):
    queryset = StructureSante.objects.all().order_by('wilaya', 'moughataa')
    serializer_class = StructureSanteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nom_etablissement', 'wilaya', 'moughataa', 'commune', 'type']
    ordering_fields = ['wilaya', 'moughataa', 'type']


def dashboard(request):
    # Filters
    wilaya = request.GET.get('wilaya')
    moughataa = request.GET.get('moughataa')
    type_fosa = request.GET.get('type')

    qs = StructureSante.objects.all().order_by('wilaya', 'moughataa', 'nom_etablissement')

    if wilaya:
        qs = qs.filter(wilaya__icontains=wilaya)
    if moughataa:
        qs = qs.filter(moughataa__icontains=moughataa)
    if type_fosa:
        qs = qs.filter(type__icontains=type_fosa)

    wilayas = StructureSante.objects.values_list('wilaya', flat=True).distinct()
    moughataas = StructureSante.objects.values_list('moughataa', flat=True).distinct()

    return render(request, 'dashboard.html', {
        'structures': qs,
        'wilayas': sorted(set(filter(None, wilayas))),
        'moughataas': sorted(set(filter(None, moughataas))),
    })
