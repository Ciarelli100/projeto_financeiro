from django.db import models
from django.contrib.auth.models import User

class TipoServico(models.Model):
    nome = models.CharField(max_length=100)
    #user = models.ForeignKey(User, on_delete=models.CASCADE)  # usuário dono do serviço
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        unique_together = ('nome', 'user') 

    def __str__(self):
        return self.nome


class db_base(models.Model):    
    
    servico_tipos = [        
        "Consultoria Completa C/Shopper",
        "Consultoria Completa S/Shopper",
        "Coloração Pessoal",
        "Armário Inteligente",
        "Consultoria Express",
        "Mala Inteligente",
        "Personal Shopper",
        "Conteudo Marcas",
        "Evento",           
    ]

    formas_pag = [
        "Cartão de Crédito",
        "Pix",
        "Débito",
    ]

    meio = [
        "Instagram",
        "Indicação",
        "Outros",
        "Eventos",
    ]

    status = [
        "Finalizado",
        "Pendente",
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True)
    cliente = models.CharField(max_length=100)
    
    #servico = models.CharField(max_length=50, choices=[(x,x) for x in servico_tipos])
    servico = models.ForeignKey(TipoServico, on_delete=models.SET_NULL, null=True, blank=True)

    valor = models.DecimalField(max_digits=10, decimal_places=2)
    desconto = models.DecimalField(max_digits=5, decimal_places=2,null=True, blank=True)
    forma_pagamento = models.CharField(max_length=20, choices=[(x,x) for x in formas_pag])  
    meio_de_entrada = models.CharField(max_length=20, choices=[(x,x) for x in meio])  
    data = models.DateField()
    status = models.CharField(max_length=20, choices=[(x,x) for x in status], null=True, blank=True) 



class db_custo(models.Model):
    
    centro = [
        "Financeiro",
        "Marketing",
        "Tecnologia",
        "Operacional",
        "Materias",
        "Custo Pessoal",
        "Jurídico",
        "Recursos Humanos",
        "Logística",
        "Vendas",
        "Pesquisa e Desenvolvimento",
        "Atendimento ao Cliente",
        "Manutenção",
        "Infraestrutura de TI",
        "Treinamento e Desenvolvimento",
        "Administração Geral",
        "Compliance",
        "Ambiental",
        "Projetos Especiais",
        "Impostos",
        "Segurança",
        "Internacional",
        "Facilities",
        "Outros",
    ]

    boolean = [
        "Sim",
        "Não",
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True)
    descricao = models.CharField(max_length=150)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    centro_custo = models.CharField(max_length=30, choices=[(x, x) for x in centro])
    recorrencia = models.CharField(max_length=3, choices=[(x, x) for x in boolean])
    data = models.DateField()


