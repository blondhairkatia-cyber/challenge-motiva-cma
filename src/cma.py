# CMA - Centro Inteligente de Monitoramento de Ativos (Sprint 1, experimento)
# Le os equipamentos simulados, calcula o Indice de Saude (0 a 100),
# classifica (normal / atencao / critico) e recomenda a acao de manutencao.
# Rodar na pasta do projeto: python src/cma.py

import csv

LIMITE_NORMAL = 70     # IS >= 70 -> normal
LIMITE_ATENCAO = 40    # 40 <= IS < 70 -> atencao ; IS < 40 -> critico
QUEDA_POR_DIA = -0.5   # tendencia pior que isso sobe um nivel


def ler_equipamentos(caminho):
    equipamentos = []
    with open(caminho, encoding='utf-8') as arquivo:
        for linha in csv.DictReader(arquivo):
            for campo in ['km', 'latitude', 'longitude', 'disponibilidade_30d', 'idade_anos', 'vida_util_anos']:
                linha[campo] = float(linha[campo])
            for campo in ['alarmes_menores_30d', 'alarmes_criticos_30d', 'falhas_90d',
                          'dias_desde_manutencao', 'intervalo_preventiva_dias', 'criticidade']:
                linha[campo] = int(linha[campo])
            if linha['vida_util_anos'] <= 0 or linha['intervalo_preventiva_dias'] <= 0:
                print(f"AVISO: {linha['id']} ignorado (vida util ou intervalo de preventiva invalido)")
                continue
            linha['disponibilidade_30d'] = min(100, max(0, linha['disponibilidade_30d']))
            equipamentos.append(linha)
    return equipamentos


def ler_historico(caminho):
    historico = {}
    with open(caminho, encoding='utf-8') as arquivo:
        for linha in csv.DictReader(arquivo):
            historico.setdefault(linha['id'], []).append((int(linha['dia']), float(linha['indice_saude'])))
    return historico


def penalidades(eq):
    p_disp = min(35, (100 - eq['disponibilidade_30d']) * 3.5)
    p_alarme = min(25, 2 * eq['alarmes_menores_30d'] + 5 * eq['alarmes_criticos_30d'])
    p_manut = min(15, 15 * eq['dias_desde_manutencao'] / eq['intervalo_preventiva_dias'])
    p_vida = min(10, 10 * eq['idade_anos'] / eq['vida_util_anos'])
    p_falha = min(15, 5 * eq['falhas_90d'])
    return {'disp': p_disp, 'alarme': p_alarme, 'manut': p_manut, 'vida': p_vida, 'falha': p_falha}


def indice_saude(eq):
    total = sum(penalidades(eq).values())
    return round(max(0, 100 - total), 1)


def classificar(eq, indice):
    if eq['estado'] == 'offline':
        return 'critico'
    if indice >= LIMITE_NORMAL:
        return 'normal'
    if indice >= LIMITE_ATENCAO:
        return 'atencao'
    return 'critico'


def faixa_criticidade(criticidade):
    if criticidade >= 4:
        return 'alta'
    if criticidade == 3:
        return 'media'
    return 'baixa'


# matriz condicao x criticidade -> acao (ver README, secao 6)
MATRIZ = {
    'normal':  {'baixa': 'Monitorar', 'media': 'Monitorar', 'alta': 'Inspecionar'},
    'atencao': {'baixa': 'Inspecionar', 'media': 'Inspecionar', 'alta': 'Programar manutencao'},
    'critico': {'baixa': 'Programar manutencao', 'media': 'Priorizar atendimento', 'alta': 'Priorizar atendimento'},
}
NIVEIS = ['normal', 'atencao', 'critico']


def regressao_linear(pontos):
    # minimos quadrados: y = a + b*x ; devolve (a, b)
    n = len(pontos)
    if n < 2:
        return (pontos[0][1] if pontos else 0), 0
    media_x = sum(x for x, y in pontos) / n
    media_y = sum(y for x, y in pontos) / n
    cima = sum((x - media_x) * (y - media_y) for x, y in pontos)
    baixo = sum((x - media_x) ** 2 for x, y in pontos)
    if baixo == 0:
        return media_y, 0
    b = cima / baixo
    a = media_y - b * media_x
    return a, b


def dias_ate_limite(a, b, dia_atual, limite):
    # quantos dias faltam para a reta cruzar o limite (None se nao esta caindo)
    if b >= 0:
        return None
    dia_cruza = (limite - a) / b
    return max(0, round(dia_cruza - dia_atual))


def chave_fila(eq):
    # maior prioridade; empate -> maior criticidade; depois menor IS
    return (eq['prioridade'], eq['criticidade'], -eq['indice'])


def ordenar_por_prioridade(lista):
    # insertion sort: maior chave primeiro
    ordenada = lista[:]
    for i in range(1, len(ordenada)):
        atual = ordenada[i]
        j = i - 1
        while j >= 0 and chave_fila(ordenada[j]) < chave_fila(atual):
            ordenada[j + 1] = ordenada[j]
            j -= 1
        ordenada[j + 1] = atual
    return ordenada


def buscar(lista, id_procurado):
    # busca linear pelo id
    for eq in lista:
        if eq['id'] == id_procurado:
            return eq
    return None


NOMES_PENALIDADE = {'disp': 'disponibilidade', 'alarme': 'alarmes', 'manut': 'preventiva atrasada',
                    'vida': 'idade', 'falha': 'falhas recentes'}


def motivo(eq):
    # explica a decisao: maior penalidade + regras especiais aplicadas
    pen = penalidades(eq)
    maior = max(pen, key=pen.get)
    texto = f"-{pen[maior]:.0f} por {NOMES_PENALIDADE[maior]}"
    if eq['estado'] == 'offline':
        texto += '; offline'
    if eq['subiu_por_tendencia']:
        texto += f"; tendencia {eq['tendencia']}/dia"
    return texto


def calcular_prioridade(eq):
    # a tendencia ja age pela condicao (regra 2 sobe um nivel -> muda a acao); a prioridade fica so com IS e
    # criticidade para continuar facil de explicar: (100 - IS) x criticidade / 5, de 0 a 100 (README 5.2)
    return round((100 - eq['indice']) * eq['criticidade'] / 5, 1)


def analisar(equipamentos, historico):
    for eq in equipamentos:
        eq['indice'] = indice_saude(eq)
        eq['condicao'] = classificar(eq, eq['indice'])
        eq['tendencia'] = None
        eq['dias_ate_critico'] = None
        eq['subiu_por_tendencia'] = False
        if eq['id'] in historico:
            pontos = historico[eq['id']]
            a, b = regressao_linear(pontos)
            eq['tendencia'] = round(b, 2)
            eq['dias_ate_critico'] = dias_ate_limite(a, b, len(pontos), LIMITE_ATENCAO)
            if b < QUEDA_POR_DIA and eq['condicao'] != 'critico':
                eq['condicao'] = NIVEIS[NIVEIS.index(eq['condicao']) + 1]
                eq['subiu_por_tendencia'] = True
        eq['acao'] = MATRIZ[eq['condicao']][faixa_criticidade(eq['criticidade'])]
        eq['prioridade'] = calcular_prioridade(eq)
        eq['motivo'] = motivo(eq)
    return equipamentos


def mostrar(equipamentos):
    print(f"{'ID':<9}{'TIPO':<8}{'KM':>6}{'IS':>7}  {'CONDICAO':<9}{'CRIT':>5}{'PRIOR':>7}  {'ACAO':<23}MOTIVO")
    for eq in equipamentos:
        print(f"{eq['id']:<9}{eq['tipo']:<8}{eq['km']:>6}{eq['indice']:>7}  {eq['condicao']:<9}"
              f"{eq['criticidade']:>5}{eq['prioridade']:>7}  {eq['acao']:<23}{eq['motivo']}")


if __name__ == '__main__':
    equipamentos = analisar(ler_equipamentos('data/equipamentos.csv'),
                            ler_historico('data/historico_indice.csv'))
    print('Fila de manutencao (maior prioridade primeiro):\n')
    mostrar(ordenar_por_prioridade(equipamentos))

    sca = buscar(equipamentos, 'SCA-001')
    print(f"\nTendencia SCA-001: {sca['tendencia']} pontos/dia -> "
          f"chega a critico (IS 40) em ~{sca['dias_ate_critico']} dias")
