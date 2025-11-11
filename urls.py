from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StructureSanteViewSet,dashboard, tableau_structures

router = DefaultRouter()  # ✅ c’est celui du REST framework, pas celui de Django DB
router.register(r'structures', StructureSanteViewSet)

urlpatterns = [
    path('api/', include(router.urls)),          # ton API REST
    path('structures/', tableau_structures),     
    path('dashboard/', dashboard, name='dashboard'),

]
