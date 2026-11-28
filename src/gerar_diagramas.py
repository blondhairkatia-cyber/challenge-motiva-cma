# Gera as imagens de docs/img usadas no README.
# Rodar na pasta do projeto: python src/gerar_diagramas.py

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from cma import ler_equipamentos, ler_historico, analisar, ordenar_por_prioridade, regressao_linear

PASTA = 'docs/img'
COR = {'normal': '#2e9e5b', 'atencao': '#e0a100', 'critico': '#d64545'}
TINTA = '#1f2933'
CINZA = '#6b7785'


def caixa(ax, x, y, w, h, titulo, texto='', cor='#e8eef5', borda='#3d5a80', tam=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12',
                                fc=cor, ec=borda, lw=1.6))
    if texto:
        ax.text(x + w / 2, y + h - 0.28, titulo, ha='center', va='top', fontsize=tam + 1,
                weight='bold', color=TINTA)
        ax.text(x + w / 2, y + h - 0.72, texto, ha='center', va='top', fontsize=tam - 1.5,
                color=TINTA, linespacing=1.35)
    else:
        ax.text(x + w / 2, y + h / 2, titulo, ha='center', va='center', fontsize=tam,
                weight='bold', color=TINTA, linespacing=1.3)


def seta(ax, x1, y1, x2, y2, texto='', cor='#3d5a80', estilo='-|>', ls='-'):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=estilo, mutation_scale=16,
                                 color=cor, lw=1.6, ls=ls))
    if texto and y1 == y2:
        ax.text((x1 + x2) / 2, y1 + 0.12, texto, fontsize=8.5, color=CINZA, ha='center', va='bottom')
    elif texto:
        ax.text((x1 + x2) / 2 + 0.12, (y1 + y2) / 2, texto, fontsize=8.5, color=CINZA, va='center')


def arquitetura():
    fig, ax = plt.subplots(figsize=(15, 9.5))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9.5)
    ax.axis('off')
    ax.text(7.5, 9.2, 'Arquitetura do CMA - Centro Inteligente de Monitoramento de Ativos',
            ha='center', fontsize=15, weight='bold', color=TINTA)

    camadas = [
        ('1. Fontes de dados', 'CFTV · PMV · SAT\nSCA · Callbox\nPlanilhas e ordens\nde serviço (OS)', '#f3e8d8', '#a0712b'),
        ('2. Aquisição', 'Coletor (API / SNMP /\nMQTT) e importação\nde CSV/planilhas\nValida formato', '#e8eef5', '#3d5a80'),
        ('3. Armazenamento', 'Cadastro de ativos\nLeituras e alarmes\nHistórico de OS\n(banco SQL)', '#e8eef5', '#3d5a80'),
        ('4. Processamento', 'Limpeza e dados\nfaltantes\nCálculo de\nindicadores (IS)', '#e8eef5', '#3d5a80'),
        ('5. Diagnóstico', 'Classifica: normal /\natenção / crítico\nTendência\n(regressão linear)', '#e6f4ea', '#2e7d4f'),
        ('6. Priorização', 'Risco = (100 − IS)\n× criticidade\nMatriz → ação\nFila ordenada', '#e6f4ea', '#2e7d4f'),
    ]
    w, h, y = 2.15, 2.1, 5.9
    for i, (t, txt, c, b) in enumerate(camadas):
        x = 0.3 + i * 2.45
        caixa(ax, x, y, w, h, t, txt, c, b)
        if i < len(camadas) - 1:
            seta(ax, x + w, y + h / 2, x + 2.45, y + h / 2)
    ax.text(7.5, 8.55, 'Fluxo: dado bruto → dado organizado → indicador → diagnóstico → decisão → ação → novo dado',
            ha='center', fontsize=10, color=CINZA)

    # apresentacao
    caixa(ax, 3.2, 1.6, 8.6, 2.0, '7. Apresentação e ação',
          'Painel do gestor: mapa dos ativos, ranking de saúde, tendências e fila de prioridade\n'
          'Alertas (e-mail / mensagem) para casos críticos   ·   Geração de ordem de serviço\n'
          'Relatórios de disponibilidade e MTBF/MTTR por tipo de equipamento',
          '#fbe9e9', '#a33a3a', tam=11)
    seta(ax, 13.5, 5.9, 10.8, 3.6, 'recomendações')
    seta(ax, 11.0, 5.9, 9.0, 3.6, 'IS, condição, tendência')

    # retroalimentacao: equipe -> historico (contorna por baixo e pela esquerda)
    caixa(ax, 12.3, 1.7, 2.4, 1.7, 'Equipe de\nmanutenção\n(campo)', cor='#f4f4f4', borda=CINZA)
    seta(ax, 11.8, 2.55, 12.3, 2.55)
    xs = [13.5, 13.5, 2.5, 2.5, 6.3]
    ys = [1.7, 0.9, 0.9, 4.6, 4.6]
    ax.plot(xs, ys, color=CINZA, lw=1.4, ls='--')
    seta(ax, 6.3, 4.6, 6.3, 5.9, cor=CINZA)
    ax.text(7.9, 0.55, 'retroalimentação: OS fechada (causa, peça trocada, tempo) volta para o histórico',
            ha='center', fontsize=9.5, color=CINZA, style='italic')
    fig.savefig(f'{PASTA}/arquitetura.png', dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def fluxograma():
    fig, ax = plt.subplots(figsize=(11, 13))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 13)
    ax.axis('off')
    ax.text(5.5, 12.7, 'Fluxograma de classificação de um equipamento', ha='center',
            fontsize=14, weight='bold', color=TINTA)

    def passo(y, txt, cor='#e8eef5', borda='#3d5a80'):
        caixa(ax, 3.0, y, 5.0, 0.8, txt, cor=cor, borda=borda, tam=9.5)

    def decisao(y, txt):
        cx, cy = 5.5, y + 0.45
        ax.add_patch(plt.Polygon([[cx, cy + 0.6], [cx + 2.2, cy], [cx, cy - 0.6], [cx - 2.2, cy]],
                                 fc='#fff7e0', ec='#a0712b', lw=1.6))
        ax.text(cx, cy, txt, ha='center', va='center', fontsize=9.5, weight='bold', color=TINTA)

    passo(11.6, 'Início: ler registro do equipamento', '#f4f4f4', CINZA)
    seta(ax, 5.5, 11.6, 5.5, 11.2)
    passo(10.4, 'Calcular 5 penalidades\n(disponib., alarmes, manutenção, vida, falhas)')
    seta(ax, 5.5, 10.4, 5.5, 10.0)
    passo(9.2, 'IS = 100 − soma das penalidades')
    seta(ax, 5.5, 9.2, 5.5, 8.85)
    decisao(7.8, 'estado = offline?')
    seta(ax, 7.7, 8.25, 9.2, 8.25, 'sim')
    caixa(ax, 9.0, 7.85, 1.8, 0.8, 'CRÍTICO', cor=COR['critico'], borda='#8a2020', tam=10)
    seta(ax, 5.5, 7.65, 5.5, 7.25, 'não')
    decisao(6.2, 'IS ≥ 70?')
    seta(ax, 7.7, 6.65, 9.2, 6.65, 'sim')
    caixa(ax, 9.0, 6.25, 1.8, 0.8, 'NORMAL', cor=COR['normal'], borda='#1d6b3d', tam=10)
    seta(ax, 5.5, 6.05, 5.5, 5.65, 'não')
    decisao(4.6, 'IS ≥ 40?')
    seta(ax, 7.7, 5.05, 9.2, 5.05, 'sim')
    caixa(ax, 9.0, 4.65, 1.8, 0.8, 'ATENÇÃO', cor=COR['atencao'], borda='#8a6400', tam=10)
    seta(ax, 3.3, 5.05, 1.9, 5.05, 'não')
    caixa(ax, 0.2, 4.65, 1.7, 0.8, 'CRÍTICO', cor=COR['critico'], borda='#8a2020', tam=10)

    passo(2.9, 'Ajuste por tendência: inclinação da regressão\n< −0,5 ponto/dia → sobe um nível', '#e6f4ea', '#2e7d4f')
    for x0, y0 in [(9.9, 4.65), (9.9, 6.25), (9.9, 7.85), (1.05, 4.65)]:
        ax.plot([x0, x0], [y0, 4.2], color='#3d5a80', lw=1.2)
    ax.plot([1.05, 9.9], [4.2, 4.2], color='#3d5a80', lw=1.2)
    seta(ax, 5.5, 4.2, 5.5, 3.7)
    seta(ax, 5.5, 2.9, 5.5, 2.5)
    passo(1.7, 'Cruzar condição × criticidade (matriz)\n→ ação + prioridade = (100 − IS) × C / 5')
    seta(ax, 5.5, 1.7, 5.5, 1.3)
    passo(0.5, 'Fim: entra na fila ordenada do painel', '#f4f4f4', CINZA)
    fig.savefig(f'{PASTA}/fluxograma_classificacao.png', dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def matriz():
    linhas = ['Crítico', 'Atenção', 'Normal']
    colunas = ['Baixa (1–2)', 'Média (3)', 'Alta (4–5)']
    acoes = [['Programar\nmanutenção', 'Priorizar\natendimento', 'Priorizar\natendimento'],
             ['Inspecionar', 'Inspecionar', 'Programar\nmanutenção'],
             ['Monitorar', 'Monitorar', 'Inspecionar']]
    cores = {'Monitorar': '#d9f0e1', 'Inspecionar': '#fff1c2', 'Programar\nmanutenção': '#ffd6a8',
             'Priorizar\natendimento': '#f6b8b8'}
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 3)
    for i in range(3):
        for j in range(3):
            a = acoes[i][j]
            ax.add_patch(plt.Rectangle((j, 2 - i), 1, 1, fc=cores[a], ec='white', lw=3))
            ax.text(j + 0.5, 2 - i + 0.5, a, ha='center', va='center', fontsize=11, weight='bold', color=TINTA)
    ax.set_xticks([0.5, 1.5, 2.5], colunas, fontsize=10)
    ax.set_yticks([2.5, 1.5, 0.5], linhas, fontsize=10)
    ax.set_xlabel('Criticidade operacional do local / função', fontsize=11)
    ax.set_ylabel('Condição (Índice de Saúde)', fontsize=11)
    ax.set_title('Matriz de decisão: condição × criticidade → ação', fontsize=13, weight='bold', pad=12)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    fig.savefig(f'{PASTA}/matriz_priorizacao.png', dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def painel(equipamentos, historico):
    fila = ordenar_por_prioridade(equipamentos)
    fig = plt.figure(figsize=(16, 10), facecolor='#f5f7fa')
    fig.suptitle('CMA · Painel operacional (protótipo com dados simulados)', fontsize=16,
                 weight='bold', color=TINTA, x=0.02, ha='left', y=0.985)
    g = fig.add_gridspec(3, 4, height_ratios=[0.45, 1.3, 1.3], hspace=0.45, wspace=0.32,
                         left=0.04, right=0.98, top=0.93, bottom=0.05)

    # KPIs
    n = {c: sum(1 for e in equipamentos if e['condicao'] == c) for c in COR}
    media = sum(e['indice'] for e in equipamentos) / len(equipamentos)
    kpis = [('Ativos monitorados', str(len(equipamentos)), TINTA), ('IS médio', f'{media:.0f}', TINTA),
            ('Em atenção', str(n['atencao']), COR['atencao']), ('Críticos', str(n['critico']), COR['critico'])]
    for i, (t, v, c) in enumerate(kpis):
        ax = fig.add_subplot(g[0, i])
        ax.axis('off')
        ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle='round,pad=0,rounding_size=0.08',
                                    fc='white', ec='#dde3ea', transform=ax.transAxes))
        ax.text(0.06, 0.68, t, fontsize=11, color=CINZA, transform=ax.transAxes)
        ax.text(0.06, 0.12, v, fontsize=26, weight='bold', color=c, transform=ax.transAxes)

    # mapa (km x lat/lon)
    ax = fig.add_subplot(g[1, 0:2])
    for e in equipamentos:
        ax.scatter(e['longitude'], e['latitude'], s=80 + e['criticidade'] * 40, color=COR[e['condicao']],
                   edgecolor='white', lw=1.2, zorder=3)
        desloca = (6, -14) if e['id'] == 'CALL-021' else (6, 5)
        ax.annotate(e['id'], (e['longitude'], e['latitude']), xytext=desloca, textcoords='offset points',
                    fontsize=8, color=TINTA)
    pts = sorted(equipamentos, key=lambda e: e['km'])
    ax.plot([e['longitude'] for e in pts], [e['latitude'] for e in pts], color='#b8c2cc', lw=4, zorder=1)
    ax.set_title('Mapa dos ativos (cor = condição, tamanho = criticidade)', fontsize=11, loc='left')
    ax.set_xlabel('longitude', fontsize=8)
    ax.set_ylabel('latitude', fontsize=8)
    ax.tick_params(labelsize=7)

    # ranking IS
    ax = fig.add_subplot(g[1, 2:4])
    orden = sorted(equipamentos, key=lambda e: e['indice'])
    ax.barh([e['id'] for e in orden], [e['indice'] for e in orden],
            color=[COR[e['condicao']] for e in orden])
    for k, e in enumerate(orden):
        ax.text(e['indice'] + 1, k, f"{e['indice']:.0f}", va='center', fontsize=8)
    ax.axvline(70, color=CINZA, ls='--', lw=1)
    ax.axvline(40, color=CINZA, ls='--', lw=1)
    ax.set_xlim(0, 105)
    ax.set_title('Comparação do Índice de Saúde (linhas: 40 e 70)', fontsize=11, loc='left')
    ax.tick_params(labelsize=8)

    # tendencias
    ax = fig.add_subplot(g[2, 0:2])
    cores_t = {'SCA-001': '#3d5a80', 'CFTV-014': '#d64545', 'PMV-007': '#2e9e5b'}
    for k, pontos in historico.items():
        xs = [p[0] for p in pontos]
        ys = [p[1] for p in pontos]
        a, b = regressao_linear(pontos)
        ax.plot(xs, ys, 'o', ms=3, color=cores_t[k], alpha=0.6)
        ax.plot([1, 40], [a + b, a + b * 40], color=cores_t[k], lw=1.8,
                label=f'{k}: {b:+.2f}/dia')
    ax.axhspan(0, 40, color=COR['critico'], alpha=0.07)
    ax.axhspan(40, 70, color=COR['atencao'], alpha=0.07)
    ax.axvline(30, color=CINZA, lw=1, ls=':')
    ax.text(30.5, 102, 'hoje → projeção', fontsize=8, color=CINZA)
    ax.set_ylim(20, 108)
    ax.set_xlabel('dia', fontsize=8)
    ax.set_title('Tendência do IS em 30 dias + projeção (regressão linear)', fontsize=11, loc='left')
    ax.legend(fontsize=8, loc='lower left')
    ax.tick_params(labelsize=8)

    # fila
    ax = fig.add_subplot(g[2, 2:4])
    ax.axis('off')
    ax.set_title('Fila de manutenção (ordenada por prioridade)', fontsize=11, loc='left')
    dados = [[e['id'], f"{e['indice']:.0f}", e['condicao'], str(e['criticidade']), f"{e['prioridade']:.0f}",
              e['acao']] for e in fila[:7]]
    tab = ax.table(cellText=dados, colLabels=['Ativo', 'IS', 'Condição', 'C', 'Prior.', 'Ação'],
                   loc='upper center', cellLoc='left', colWidths=[0.14, 0.08, 0.14, 0.06, 0.1, 0.34])
    tab.auto_set_font_size(False)
    tab.set_fontsize(9)
    tab.scale(1, 1.55)
    for (r, c), cel in tab.get_celld().items():
        cel.set_edgecolor('#dde3ea')
        if r == 0:
            cel.set_facecolor('#e8eef5')
            cel.set_text_props(weight='bold')
        elif c == 2:
            cel.set_facecolor(COR[dados[r - 1][2]])
            cel.set_text_props(color='white', weight='bold')
    fig.savefig(f'{PASTA}/painel_prototipo.png', dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == '__main__':
    os.makedirs(PASTA, exist_ok=True)
    eqs = analisar(ler_equipamentos('data/equipamentos.csv'), ler_historico('data/historico_indice.csv'))
    hist = ler_historico('data/historico_indice.csv')
    arquitetura()
    fluxograma()
    matriz()
    painel(eqs, hist)
    print('imagens geradas em', PASTA)
