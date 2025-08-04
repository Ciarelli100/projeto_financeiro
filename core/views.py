from django.shortcuts import render, redirect, get_object_or_404
from .models import  db_base, db_custo
from django.db.models import Sum, Avg
from .forms import DbBaseForm, db_custoForm
from datetime import date
from django.db.models.functions import TruncMonth, ExtractYear
import calendar
from dateutil.relativedelta import relativedelta
from django.db.models import F, Value
from django.db.models.fields import CharField
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.cache import never_cache

from itertools import chain

from rest_framework import generics
from .serializers import receitaSerializer, custoSerializer

from rest_framework.permissions import IsAuthenticated

from decimal import Decimal

# Login
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard3')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)  # <== PASSA o user aqui!
            return redirect('dashboard3')
        else:
            messages.error(request, 'Usuário ou senha inválidos.')
    return render(request, 'login.html')

# Logout
def logout_view(request):
    logout(request)
    return redirect('login')


@never_cache
@login_required
def adicionar_transacao(request):
    if request.method == "POST":
        form = DbBaseForm(request.POST, user=request.user)  # <-- PASSANDO USER AQUI
        #form = DbBaseForm(request.POST) ## puxa o formulario
        if form.is_valid():
            # Atribui o usuário logado

            
            #form.save() #salva no banco de dados
            #return redirect('dashboard3')  # ou para onde quiser
            
            transacao = form.save(commit=False)  # não salva ainda
            transacao.user = request.user

            # Acesse os dados limpos
            valor = transacao.valor
            #desconto = transacao.desconto or 0  # caso desconto venha vazio
            desconto = transacao.desconto or Decimal('0')  # garante que é Decimal

            # Aplica o cálculo
            #valor_com_desconto = valor * (1 - (desconto / 100))
            valor_com_desconto = valor * (Decimal('1') - (desconto / Decimal('100')))

            # Substitui o valor no objeto
            transacao.valor = valor_com_desconto

            transacao.save()  # agora salva com o valor alterado
            return redirect('dashboard3')           
            
    else:
        #form = DbBaseForm()
        form = DbBaseForm(user=request.user)  # <-- PASSANDO USER AQUI TAMBÉM
    return render(request, "formulario.html", {'form': form})


@never_cache
@login_required
def adicionar_custo(request):
    if request.method == "POST":
        form = db_custoForm(request.POST) ## puxa o formulario
        if form.is_valid():
            custo = form.save(commit=False)  # não salva ainda
            custo.user = request.user        # atribui o usuário logado
            custo.save()                    # salva no banco
            return redirect('dashboard3')  # ou para onde quiser
    else:
        form = db_custoForm(request.POST)
    return render(request, "formulario_custo.html", {'form': form})

@never_cache
@login_required
def dashboard3(request):
       #tirando o valor dos cartões::
    mes_atual = date.today()
    mes_retrasado_data = mes_atual - relativedelta(months=1)

    Historico_faturamento_mes = db_base.objects.filter(
        user=request.user,  # <-- filtro pelo usuário logado
        data__month=mes_atual.month,
        data__year=mes_atual.year,
        valor__gt=0
    ).annotate(
        fonte=F('cliente'),
        descricao_custom=F('servico__nome'),
        valor_faturado=F('valor'),
        tipo=Value('Entrada', output_field=CharField()),
        dataa=F('data')  # também aqui

    ).values(
        'fonte',
        'descricao_custom',
        'valor_faturado',
        'tipo',
        'dataa'
    )
 
    faturamento_mes = db_base.objects.filter(
        user=request.user,  # <-- filtro pelo usuário logado
        data__month  = mes_atual.month,
        data__year = mes_atual.year   
    ).filter(valor__gt=0).aggregate(total = Sum('valor')).get('total') or 0 #total do mes
    
    faturamento_mes_retrasado = db_base.objects.filter(
        user=request.user,  # <-- filtro pelo usuário logado        
        data__month=mes_retrasado_data.month,
        data__year = mes_atual.year   
    ).filter(valor__gt=0).aggregate(total = Sum('valor')).get('total') or 0 #total do mes


    if faturamento_mes_retrasado != 0:
        percentual = (faturamento_mes - faturamento_mes_retrasado) / faturamento_mes_retrasado
        percentual = round(percentual * 100, 2)
    else:
        percentual = 0    
    
    #calculo de meta    
    meta_fatu = 12000
    if faturamento_mes!= 0:
        percentual_da_meta = faturamento_mes / meta_fatu
        percentual_da_meta = round(percentual_da_meta * 100, 2)
    else:
        percentual_da_meta = 0
    
    
    faturamento_total = db_base.objects.filter(user=request.user,valor__gt=0).aggregate(total = Sum('valor')).get('total') #total    #agregate calcula a soma em uma unica linha de resultado
    
    #Para o Gráfico de linha::
    receitas = (
        db_base.objects
        .filter(user=request.user,valor__gt=0)
        .annotate(year=ExtractYear('data'))  # extrai o ano
        .filter(year=mes_atual.year)       
        .annotate(month=TruncMonth('data'))
        .values('month')
        .annotate(total=Sum('valor')) #agrupa por grupo
        .order_by('month')
        )

    # Agrupar por mês e somar despesas
    despesas = (
        db_custo.objects #acessa a base
        .annotate(year=ExtractYear('data'))  # extrai o ano
        .filter(user=request.user,year=mes_atual.year)           
        .annotate(month=TruncMonth('data')) #consolida para a mesma data 2025-05-10, month vira 2025-05-01
        .values('month') #mostrar apenas o month
        .annotate(total=Sum('valor')) #soma os registros do mesmo mes
        .order_by('month') #ordena na mais recente
    )
    
    # Preencher os meses com dados
    meses_labels = []
    receitas_data = []
    despesas_data = []

    for mes in range(1, 13):
        label = calendar.month_abbr[mes]  # Jan, Feb, ...
        meses_labels.append(label)

        r = next((x['total'] for x in receitas if x['month'].month == mes), 0)
        d = next((x['total'] for x in despesas if x['month'].month == mes), 0)

        receitas_data.append(float(r))
        despesas_data.append(abs(float(d)))  # tirar sinal negativo
    
    
    #Para o Gráfico de linha::
    #esse aqui é tipo o group by       
    dados_pizza = (db_base.objects.filter(user=request.user,
        data__month  = mes_atual.month,
        data__year = mes_atual.year   
    )                   
    .values('servico__nome')
    .annotate(total=Sum('valor'))
    )
    
 
    # Convertendo para listas simples
    #produtos_pizza = [d['servico__nome'] for d in dados_pizza]
    produtos_pizza = [d['servico__nome'] if d['servico__nome'] is not None else 'Sem Serviço' for d in dados_pizza]
    valores_pizza = [float(d['total']) for d in dados_pizza]

    print(produtos_pizza)
    print(valores_pizza)
    
    ##parte de custoss ######   
    historico_custo = db_custo.objects.filter(
        user=request.user,        
        data__year=mes_atual.year ,
        data__month=mes_atual.month
    ).annotate(       
        fonte=F('descricao'),
        descricao_custom=F('centro_custo'),
        valor_faturado=F('valor'),
        tipo=Value('Saída', output_field=CharField()),
        dataa=F('data')  # também aqui

    ).values(
        'fonte',
        'descricao_custom',
        'valor_faturado',
        'tipo',
        'dataa'
    )

    #juncao das duas tabelas de custo e faturamento       
    #resultado_final = Historico_faturamento_mes.union(historico_custo)
    #resultado_final = Historico_faturamento_mes.union(historico_custo).order_by('-dataa')
    resultado_final = list(chain(Historico_faturamento_mes, historico_custo))
    resultado_final.sort(key=lambda x: x['dataa'], reverse=True)
        
    despesa_mes = db_custo.objects.filter(
        user=request.user,
        data__month  = mes_atual.month,
        data__year = mes_atual.year   
    ).aggregate(total = Sum('valor')).get('total') or 0 #total do mes
    
    
    despesa_mes_retrasado_custo = db_custo.objects.filter(
        user=request.user,
        data__month=mes_retrasado_data.month,
        data__year = mes_atual.year   
    ).aggregate(total = Sum('valor')).get('total') or 0 #total do mes


    if despesa_mes_retrasado_custo != 0:
        percentual_custo = (despesa_mes - despesa_mes_retrasado_custo) / despesa_mes_retrasado_custo
        percentual_custo = round(percentual_custo * 100, 2)
    else:
        percentual_custo = 0    
       
    
    #Para o Gráfico de pizza::
    #esse aqui é tipo o group by       
    custo_pizza = (db_custo.objects.filter(
        user=request.user,
        data__month  = mes_atual.month,
        data__year = mes_atual.year   
    )                      
    .values('centro_custo')
    .annotate(total=Sum('valor'))
    )
    
 
    # Convertendo para listas simples
    centro_custo_pizza = [d['centro_custo'] for d in custo_pizza]
    custo_pizza_valores = [float(d['total']) for d in custo_pizza]   
    
    
   
    ##parte de receita liquida ######   
    receita_liquida = faturamento_mes - despesa_mes
    receita_liquida_mes_passado = faturamento_mes_retrasado - despesa_mes_retrasado_custo

    if receita_liquida_mes_passado != 0:
        percentual_receita = (receita_liquida - receita_liquida_mes_passado) / abs(receita_liquida_mes_passado)
        percentual_receita = round(percentual_receita * 100, 2)
    else:
        percentual_receita = 0    
    
    return render(request, 'dashboard3.html',                 
                  {'total_mes': faturamento_mes,
                   'total': faturamento_total,
                    'meses_labels': meses_labels,
                    'receitas_data': receitas_data,
                    'despesas_data': despesas_data,
                    'resultado_final': resultado_final,
                    'percentual': percentual,
                    'percentual_da_meta':percentual_da_meta,
                    'meta':meta_fatu,
                    'despesa_mes':despesa_mes,
                    'percentual_custo':percentual_custo,
                    'receita_liquida':receita_liquida,
                    'percentual_receita':percentual_receita,
                    'produtos_pizza':produtos_pizza,
                    'valores_pizza':valores_pizza,
                    'centro_custo_pizza':centro_custo_pizza,
                    'custo_pizza_valores':custo_pizza_valores,                   
                   
                   }
                  
)


@never_cache
@login_required
def tabela_clientes(request):
    meses_distintos = (
            db_base.objects.annotate(mes=TruncMonth('data'))
            .filter(user=request.user)
            .values_list('mes', flat=True)
            .distinct()
            .order_by('-mes')
        )
    
    #tirando o valor dos cartões::
    mes_atual = date.today()
    mes_retrasado_data = mes_atual - relativedelta(months=1)    
    
    mes_escolhido = request.GET.get('mes') #Pega da URL depois de mes exemplo: '2025-05'
       
    if mes_escolhido:
        try:
            ano, mes = map(int, mes_escolhido.split('-'))
            data_escolhida = date(ano, mes, 1)
        except ValueError:
            # Valor inválido: usar data atual como fallback
            data_escolhida = date.today()
            ano = data_escolhida.year
            mes = data_escolhida.month
    else:
        # Se não foi passado nenhum valor (None ou vazio)
        data_escolhida = date.today()
        ano = data_escolhida.year
        mes = data_escolhida.month

      
    # Data do mês anterior à data escolhida
    mes_anterior_data = data_escolhida - relativedelta(months=1)

    # Faturamento do mês atual (ou mês filtrado)
    faturamento_mes = db_base.objects.filter(user=request.user,
        data__year=ano,
        data__month=mes,
        valor__gt=0
    ).aggregate(total=Sum('valor')).get('total') or 0

    # Faturamento do mês atual (ou mês filtrado)
    custo_mes = db_custo.objects.filter(user=request.user,
        data__year=ano,
        data__month=mes,
        valor__gt=0
    ).aggregate(total=Sum('valor')).get('total') or 0



    # Cálculo da meta
    meta_fatu = 12000
    if faturamento_mes != 0:
        percentual_da_meta = faturamento_mes / meta_fatu
        percentual_da_meta = round(percentual_da_meta * 100, 2)
    else:
        percentual_da_meta = 0


    # Pegando todas as transações
    ultimas_transacoes = db_base.objects.order_by('-data').filter(user=request.user,
        data__year=ano,
        data__month=mes)
    
    historico_custo = db_custo.objects.order_by('-data').filter(user=request.user,
        data__year=ano,
        data__month=mes)

    #receita liquida
    receita_liq = faturamento_mes - custo_mes

    #=média de desconto::
    media_desconto = db_base.objects.filter(user=request.user,
        data__year=ano,
        data__month=mes,
        valor__gt=0
    ).aggregate(media=Avg('desconto')).get('media') or 0


    return render(request, 'tabela_clientes.html',
        {
            'total_mes': faturamento_mes,
            'historico_custo': historico_custo,
            'total_mes': faturamento_mes,
            'receita_liq': receita_liq,
            'custo_mes': custo_mes,
            'ultimas_transacoes': ultimas_transacoes,
            'percentual_da_meta': percentual_da_meta,
            'meta': meta_fatu,
            'meses_distintos': meses_distintos,
            'media_desconto':media_desconto,
        }
    )

@never_cache
@login_required
def cartao_cliente(request, id):
    cliente = get_object_or_404(db_base, id=id)
    editar = request.GET.get("editar") == "true"
    form = None  # inicializa a variável para evitar erro

    if request.method == 'POST':
        if 'salvar' in request.POST:  # era 'editar', mas o botão chama 'salvar'
            form = DbBaseForm(request.POST, instance=cliente)
            if form.is_valid():
                form.save()
                return redirect('tabela_clientes')
        elif 'excluir' in request.POST:
            cliente.delete()
            return redirect('tabela_clientes')  # ou a página principal da lista
    else:
        form = DbBaseForm(instance=cliente) if editar else None

    return render(request, 'detalhe_cliente.html', {
        'cliente': cliente,
        'form': form,
        'editar': editar
    })        

@never_cache
@login_required
def cartao_custo(request, id):
    cliente = get_object_or_404(db_custo, id=id)
    editar = request.GET.get("editar") == "true"
    form = None  # inicializa a variável para evitar erro

    if request.method == 'POST':
        if 'salvar' in request.POST:  # era 'editar', mas o botão chama 'salvar'
            form = db_custoForm(request.POST, instance=cliente)
            if form.is_valid():
                form.save()
                return redirect('tabela_clientes')
        elif 'excluir' in request.POST:
            cliente.delete()
            return redirect('tabela_clientes')  # ou a página principal da lista
    else:
        form = db_custoForm(instance=cliente) if editar else None

    return render(request, 'detalhe_custo.html', {
        'cliente': cliente,
        'form': form,
        'editar': editar
    })   
    
    
#api para puxar backup
# GET + POST
class receitaListCreateView(generics.ListCreateAPIView):   
    permission_classes = [IsAuthenticated]
    queryset = db_base.objects.all()
    serializer_class = receitaSerializer

#api para puxar backup
# GET + POST
class custoListCreateView(generics.ListCreateAPIView):  # classe generica do DRF que ja fornece o comportamento de GET e POST:: 
    permission_classes = [IsAuthenticated]
    queryset = db_custo.objects.all() #select de todos os objetos
    serializer_class = custoSerializer # transforma em JSON o select do queryset