from django import forms
from .models import db_base, db_custo,TipoServico  



class DbBaseForm(forms.ModelForm):
    class Meta:
        model = db_base
        exclude = ['user']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cliente': forms.TextInput(attrs={'class': 'form-control'}),
            'servico': forms.Select(attrs={'class': 'form-select'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01','id':'valor'}),
            'desconto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01','id':'desconto'}),
            'forma_pagamento': forms.Select(attrs={'class': 'form-select'}),
            'meio_de_entrada': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }        
        
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)  # pega o user passado lá do admin
        super().__init__(*args, **kwargs)
        if user and not user.is_superuser:
            # filtra o queryset para mostrar só os serviços do user logado
            self.fields['servico'].queryset = TipoServico.objects.filter(user=user)
        
        
        




class db_custoForm(forms.ModelForm):
    class Meta:
        model = db_custo
        exclude = ['user']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'descricao': forms.TextInput(attrs={'class': 'form-control'}),
            'centro_custo': forms.Select(attrs={'class': 'form-select'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'recorrencia': forms.Select(attrs={'class': 'form-control'}),
        }