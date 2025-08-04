from rest_framework import serializers
from .models import db_base,db_custo


class receitaSerializer(serializers.ModelSerializer):
    servico = serializers.StringRelatedField()

    class Meta:
        model = db_base
        fields = ['id', 'cliente', 'servico','valor','desconto',
                  'forma_pagamento',
                  'meio_de_entrada', 'data','status'
                  ]
        
class custoSerializer(serializers.ModelSerializer):
    class Meta:
        model = db_custo
        fields = ['id', 'descricao', 'valor','centro_custo','recorrencia','data'
                  ]