# Testes do cma.py (so biblioteca padrao, sem instalar nada)
# Rodar na pasta do projeto: python -m unittest discover tests -v

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import cma

PASTA = os.path.join(os.path.dirname(__file__), '..')


def equipamento(**mudancas):
    # equipamento perfeito (IS 100); cada teste muda so o que precisa
    eq = {'id': 'TESTE-1', 'tipo': 'PMV', 'km': 10.0, 'estado': 'online',
          'disponibilidade_30d': 100.0, 'alarmes_menores_30d': 0, 'alarmes_criticos_30d': 0,
          'falhas_90d': 0, 'dias_desde_manutencao': 0, 'intervalo_preventiva_dias': 90,
          'idade_anos': 0.0, 'vida_util_anos': 10.0, 'criticidade': 3}
    eq.update(mudancas)
    return eq


class TestIndiceSaude(unittest.TestCase):
    def test_equipamento_perfeito_vale_100(self):
        self.assertEqual(cma.indice_saude(equipamento()), 100)

    def test_penalidades_respeitam_o_teto(self):
        pior = equipamento(disponibilidade_30d=0, alarmes_menores_30d=50, alarmes_criticos_30d=50,
                           falhas_90d=20, dias_desde_manutencao=900, idade_anos=30)
        pen = cma.penalidades(pior)
        self.assertEqual(pen, {'disp': 35, 'alarme': 25, 'manut': 15, 'vida': 10, 'falha': 15})
        self.assertEqual(cma.indice_saude(pior), 0)

    def test_conta_do_readme(self):
        # 98% de disponibilidade -> 2 x 3,5 = 7 pontos; 1 alarme critico -> 5 pontos
        eq = equipamento(disponibilidade_30d=98, alarmes_criticos_30d=1)
        self.assertEqual(cma.indice_saude(eq), 88)


class TestClassificacao(unittest.TestCase):
    def test_faixas(self):
        eq = equipamento()
        self.assertEqual(cma.classificar(eq, 70), 'normal')
        self.assertEqual(cma.classificar(eq, 69.9), 'atencao')
        self.assertEqual(cma.classificar(eq, 40), 'atencao')
        self.assertEqual(cma.classificar(eq, 39.9), 'critico')

    def test_offline_e_sempre_critico(self):
        self.assertEqual(cma.classificar(equipamento(estado='offline'), 95), 'critico')

    def test_matriz_criticidade_alta_em_atencao(self):
        self.assertEqual(cma.MATRIZ['atencao'][cma.faixa_criticidade(5)], 'Programar manutencao')


class TestTendencia(unittest.TestCase):
    def test_reta_exata(self):
        pontos = [(x, 100 - 2 * x) for x in range(1, 11)]
        a, b = cma.regressao_linear(pontos)
        self.assertAlmostEqual(a, 100)
        self.assertAlmostEqual(b, -2)

    def test_poucos_pontos_nao_quebram(self):
        self.assertEqual(cma.regressao_linear([]), (0, 0))
        self.assertEqual(cma.regressao_linear([(1, 80.0)]), (80.0, 0))
        self.assertEqual(cma.regressao_linear([(5, 80.0), (5, 60.0)]), (70.0, 0))

    def test_dias_ate_limite(self):
        # IS = 100 - 2x cruza 40 no dia 30; hoje e dia 10 -> faltam 20
        self.assertEqual(cma.dias_ate_limite(100, -2, 10, 40), 20)
        self.assertIsNone(cma.dias_ate_limite(100, 0.5, 10, 40))

    def test_queda_forte_sobe_um_nivel(self):
        historico = {'TESTE-1': [(d, 95 - d) for d in range(1, 31)]}  # cai 1 ponto/dia
        eq = cma.analisar([equipamento()], historico)[0]
        self.assertEqual(eq['condicao'], 'atencao')
        self.assertTrue(eq['subiu_por_tendencia'])
        self.assertIn('tendencia', eq['motivo'])


class TestFila(unittest.TestCase):
    def test_ordem_e_desempate(self):
        lista = [{'id': 'A', 'prioridade': 20, 'criticidade': 2, 'indice': 50},
                 {'id': 'B', 'prioridade': 50, 'criticidade': 3, 'indice': 30},
                 {'id': 'C', 'prioridade': 20, 'criticidade': 5, 'indice': 80},
                 {'id': 'D', 'prioridade': 20, 'criticidade': 5, 'indice': 60}]
        ids = [eq['id'] for eq in cma.ordenar_por_prioridade(lista)]
        self.assertEqual(ids, ['B', 'D', 'C', 'A'])

    def test_busca(self):
        lista = [{'id': 'A'}, {'id': 'B'}]
        self.assertEqual(cma.buscar(lista, 'B'), {'id': 'B'})
        self.assertIsNone(cma.buscar(lista, 'Z'))


class TestDadosReais(unittest.TestCase):
    def setUp(self):
        self.equipamentos = cma.analisar(
            cma.ler_equipamentos(os.path.join(PASTA, 'data', 'equipamentos.csv')),
            cma.ler_historico(os.path.join(PASTA, 'data', 'historico_indice.csv')))

    def test_topo_da_fila_e_o_pmv_da_serra(self):
        fila = cma.ordenar_por_prioridade(self.equipamentos)
        self.assertEqual(fila[0]['id'], 'PMV-003')
        self.assertEqual(fila[0]['acao'], 'Priorizar atendimento')

    def test_sca001_sobe_por_tendencia(self):
        sca = cma.buscar(self.equipamentos, 'SCA-001')
        self.assertTrue(sca['subiu_por_tendencia'])
        self.assertEqual(sca['condicao'], 'atencao')

    def test_linha_invalida_e_ignorada(self):
        with open(os.path.join(PASTA, 'data', 'equipamentos.csv'), encoding='utf-8') as original:
            cabecalho = original.readline()
        campos = cabecalho.strip().split(',')
        valores = {c: '1' for c in campos}
        valores.update({'id': 'RUIM-1', 'tipo': 'PMV', 'estado': 'online', 'vida_util_anos': '0'})
        with tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False, encoding='utf-8') as arq:
            arq.write(cabecalho + ','.join(valores[c] for c in campos) + '\n')
        try:
            self.assertEqual(cma.ler_equipamentos(arq.name), [])
        finally:
            os.remove(arq.name)


if __name__ == '__main__':
    unittest.main()
