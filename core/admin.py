from django.contrib import admin
from .models import TipoServico, db_base  # importe seu modelo db_base

#@admin.register(TipoServico)
#class TipoServicoAdmin(admin.ModelAdmin):
#    list_display = ['nome']
    
    
@admin.register(TipoServico)
class TipoServicoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'user']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs  # superusuário vê tudo
        return qs.filter(user=request.user) 

