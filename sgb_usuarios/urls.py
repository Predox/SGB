from django.urls import path
from . import views

urlpatterns = [
    path('cadastra/', views.cadastra_usuario, name='cadastra'),
    path('', views.login_usuario, name='login'),
    
]
