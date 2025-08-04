"""
URL configuration for meuprojeto project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from core.views import  adicionar_transacao,dashboard3, tabela_clientes,adicionar_custo, cartao_cliente, cartao_custo,login_view,receitaListCreateView,custoListCreateView
from django.contrib.auth.views import LogoutView

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    
    path("admin/", admin.site.urls),
    path('', login_view, name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    path("adicionar/", adicionar_transacao, name="adicionar_transacao"),
    path("adicionar_custo/", adicionar_custo, name="adicionar_custo"),
    path("dashboard3/", dashboard3, name="dashboard3"),
    path("clientes/", tabela_clientes, name="tabela_clientes"),
    path('cliente/<int:id>/', cartao_cliente, name='detalhe_cliente'),
    path('custo/<int:id>/', cartao_custo, name='cartao_custo'),
     
    
    path('api_clientes/', receitaListCreateView.as_view(), name='receita-list'),
    path('api_custo/', custoListCreateView.as_view(), name='custo-detail'),
    
    #URL QUE PUXA TOKEN
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    

]
