# CMA · Centro Inteligente de Monitoramento de Ativos Rodoviários

**Challenge FIAP 2026.2 · Motiva · Sprint 1 (pesquisa e documentação)**

| | |
|---|---|
| **Equipe** | Fhilipe Gasques Gregório (equipe individual) |
| **Integrante** | Fhilipe Gasques Gregório · RM 574609 |
| **Curso** | Ciência da Computação · FIAP |

> **Pergunta central:** como transformar dados de condição de ativos rodoviários em decisões de manutenção preditiva, rastreáveis e orientadas por risco?
>
> **Resposta proposta em uma frase:** juntar cadastro, alarmes e histórico de cada equipamento num só lugar, calcular um **Índice de Saúde (IS) de 0 a 100**, olhar a **tendência** desse índice e cruzar a condição com a **criticidade do local** para gerar uma **fila de manutenção ordenada** com a ação recomendada.

![Painel do CMA (protótipo com dados simulados)](docs/img/painel_prototipo.png)

---

## Sumário

1. [Problema e contexto](#1-problema-e-contexto)
2. [Frente 1 — contexto e problema](#2-frente-1--contexto-e-problema) · aprofundamento **C (cenários)**
3. [Frente 2 — base técnica e organização dos dados](#3-frente-2--base-técnica-e-organização-dos-dados) · aprofundamento **C (índice de saúde)** + fluxograma (B)
4. [Dados e indicadores do CMA](#4-dados-e-indicadores-do-cma)
5. [Frente 3 — arquitetura e inteligência de decisão](#5-frente-3--arquitetura-e-inteligência-de-decisão) · aprofundamentos **A (regras)** e **C (arquitetura)**
6. [Painel operacional](#6-painel-operacional)
7. [Papel da análise computacional e da IA](#7-papel-da-análise-computacional-e-da-ia)
8. [Plano da Sprint 02](#8-plano-da-sprint-02)
9. [Estrutura do repositório e como rodar](#9-estrutura-do-repositório-e-como-rodar)
10. [Uso de IA neste trabalho](#10-uso-de-ia-neste-trabalho)
11. [Referências](#11-referências)

---

## 1. Problema e contexto

A **Motiva** (nome adotado em 2025 pelo antigo Grupo CCR) é uma das maiores empresas de infraestrutura de mobilidade do Brasil, com concessões de rodovias, trilhos e aeroportos. Nas rodovias, a operação depende de equipamentos tecnológicos espalhados por centenas de quilômetros: câmeras (CFTV), painéis de mensagens variáveis (PMV), sensores de tráfego (SAT), estações meteorológicas (SCA) e telefones de emergência (Callbox). Todos eles alimentam o Centro de Controle Operacional (CCO), que decide onde mandar guincho, ambulância ou inspeção e o que avisar ao motorista.

O problema não é a falta de dados, e sim a **dispersão**:

- alarmes ficam no sistema de cada fabricante;
- o histórico de manutenção fica em ordens de serviço e planilhas;
- a criticidade do local (túnel, serra, trecho com neblina) está na cabeça de quem conhece a rodovia.

Com isso, a equipe de manutenção tende a atender **quem grita mais alto** (o equipamento com mais alarmes) e não **quem representa mais risco**. Um PMV com 3 alarmes críticos antes de uma serra é mais urgente do que uma câmera de pedágio com 10 alarmes leves — mas uma lista simples de alarmes não mostra isso.

O ponto de partida do CMA é que a ARTESP (agência reguladora de SP) já trata CFTV, SAT, PMV, estações meteorológicas e call boxes como equipamentos com **estado operacional inspecionado** e indicadores de desempenho que entram na avaliação da concessão. Ou seja: disponibilidade de equipamento não é só questão técnica, é também **contratual**.

---

## 2. Frente 1 — contexto e problema

### 2.1 Principais equipamentos e como contribuem para a segurança

| Equipamento | O que faz | Contribuição para segurança e continuidade |
|---|---|---|
| **CFTV** (câmeras fixas e PTZ) | Envia vídeo ao CCO; com análise de vídeo, detecta veículo parado, acidente e fila | Detecção rápida de incidente → resposta mais rápida, menos acidentes secundários |
| **PMV** (painel de mensagens variáveis) | Mostra avisos ao motorista: acidente à frente, neblina, obra, desvio | Avisa antes do perigo; sem PMV o motorista chega ao problema sem aviso |
| **SAT** (sistema de análise de tráfego: laço indutivo, radar) | Conta veículos, mede velocidade e ocupação por faixa | Detecta congestionamento, alimenta tempo de viagem e planejamento |
| **SCA / estação meteorológica** | Mede visibilidade, chuva, vento, temperatura do asfalto | Dispara alerta de neblina e pista molhada, aciona o PMV |
| **Callbox** (telefone de emergência) | Liga o usuário ao CCO; instalado em intervalos regulares ao longo da pista | Canal de socorro onde não há sinal de celular |

Esses equipamentos funcionam em **cadeia**: a estação meteorológica detecta neblina → o CCO confirma pela câmera → o PMV avisa o motorista. Se um elo falha, a cadeia toda perde valor.

### 2.2 Falhas, sinais de problema e impacto da indisponibilidade

| Equipamento | Falhas comuns | Dados que denunciam o problema | Impacto da indisponibilidade |
|---|---|---|---|
| CFTV | Perda de vídeo, lente suja/embaçada, falha do PTZ, queda de link | Perda de pacotes, quadros por segundo, tempo offline, alarmes de "sem sinal" | Ponto cego: incidente demora a ser visto |
| PMV | Módulos de LED apagados, falha da controladora, falta de energia | % de pixels com falha, temperatura interna, alarmes de comunicação | Motorista não recebe o aviso de risco |
| SAT | Laço indutivo rompido, radar desalinhado, contagem incoerente | Contagem zerada ou muito diferente da faixa vizinha, tempo offline | Congestionamento detectado tarde, dados de tráfego errados |
| SCA | Sensor de visibilidade com desvio (drift), falha de bateria/painel solar | Leitura “travada”, diferença para estação vizinha, tensão de bateria | Neblina sem alerta → risco de engavetamento |
| Callbox | Sem tom, bateria fraca, vandalismo, falha de rádio | Autoteste diário falhou, tensão, chamadas que caem | Usuário sem socorro em área sem celular |

O ponto importante para o CMA: quase todas as falhas **dão sinais antes** — o número de alarmes sobe, a disponibilidade cai alguns pontos, a manutenção atrasa. É isso que a manutenção preditiva usa.

### 2.3 Corretiva × preventiva × preditiva

| Tipo | Quando acontece | Vantagem | Desvantagem |
|---|---|---|---|
| **Corretiva** | Depois da falha | Não gasta nada antes do problema | Equipamento parado sem aviso; custo e risco maiores |
| **Preventiva** | Em intervalo fixo (ex.: a cada 180 dias) | Previsível, fácil de planejar | Troca peça boa e não pega falha que surge entre visitas |
| **Preditiva** | Quando os dados indicam degradação | Age no momento certo, antes da falha | Precisa de dados contínuos e de um modelo confiável |

**Análise da equipe.** Para equipamentos de rodovia, a corretiva pura é a pior opção porque o custo de um PMV apagado não é a peça, é o acidente que ele deixou de evitar. A preventiva continua necessária (limpeza de lente, teste de bateria), mas trata todos os equipamentos como iguais. A preditiva permite **mudar a ordem da fila**: o técnico vai primeiro onde o risco está crescendo. Por isso o CMA usa a preventiva como base (o atraso dela entra no índice) e a preditiva para priorizar.

### 2.4 Aprofundamento escolhido — Opção C: cenários operacionais

Os três cenários usam registros simulados do arquivo [`data/equipamentos.csv`](data/equipamentos.csv). Os valores do Índice de Saúde (IS) vêm do modelo da [seção 3.4](#34-aprofundamento--opção-c-índice-de-saúde-de-0-a-100).

#### Cenário 1 — Normal: PMV-007 (painel de acesso urbano, km 30,2)

| Dado | Valor |
|---|---|
| Estado | online |
| Disponibilidade (30 dias) | 99,9 % |
| Alarmes menores / críticos (30 dias) | 0 / 0 |
| Falhas (90 dias) | 0 |
| Última manutenção | há 20 dias (preventiva a cada 180) |
| Idade / vida útil | 1 / 10 anos |
| **IS** | **97,0 → normal** · tendência estável (+0,01/dia) |

- **Riscos:** baixos; o principal é falha súbita de energia.
- **Ação recomendada:** **monitorar** e manter a preventiva no calendário.

#### Cenário 2 — Atenção: CFTV-014 (câmera fixa de túnel, km 52,1)

| Dado | Valor |
|---|---|
| Estado | online |
| Disponibilidade (30 dias) | 96,5 % (≈ 25 h fora do ar no mês) |
| Alarmes menores / críticos | 6 / 1 |
| Falhas (90 dias) | 1 |
| Última manutenção | há 150 dias (de 180) |
| Idade / vida útil | 5 / 8 anos |
| **IS** | **47,0 → atenção** · tendência −0,45/dia (chega a 40 em ~15 dias) |

- **Riscos:** túnel é ponto em que o CCO **depende** da câmera; quedas intermitentes viram ponto cego justamente onde um acidente é mais grave.
- **Ação recomendada:** como a criticidade do túnel é alta (5), a matriz manda **programar manutenção** (limpeza, troca de fonte/conector), sem esperar a preventiva vencer.

#### Cenário 3 — Crítico: PMV-003 (painel antes do trecho de serra, km 61,0)

| Dado | Valor |
|---|---|
| Estado | degradado (módulos de LED apagados) |
| Disponibilidade (30 dias) | 92,0 % |
| Alarmes menores / críticos | 8 / 3 |
| Falhas (90 dias) | 2 |
| Última manutenção | há 200 dias (preventiva **vencida**) |
| Idade / vida útil | 7 / 10 anos |
| **IS** | **15,0 → crítico** |

- **Riscos:** é o último aviso antes da serra; mensagem ilegível em dia de neblina é risco direto de engavetamento.
- **Ação recomendada:** **priorizar atendimento** (primeiro da fila, prioridade 85/100) e, até o reparo, usar **PMV móvel** (o guincho com painel) no mesmo trecho.

**O que os cenários mostram:** a nota sozinha não decide. O SAT-005 está offline e tem IS pior (38,7) que o CFTV-014 (47,0), mas fica **atrás** dele na fila: o trecho do SAT tem outro sensor cobrindo a faixa, enquanto a câmera do túnel não tem substituta. A ordem depende de condição **e** de onde o equipamento está.

---

## 3. Frente 2 — base técnica e organização dos dados

### 3.1 Cadastro e histórico de cada equipamento

O CMA separa os dados em **quatro grupos**. Essa separação evita repetir o cadastro em cada leitura e permite consultar o histórico por data.

| Grupo | Atributos | Muda com que frequência |
|---|---|---|
| **Cadastro (identificação e localização)** | `id`, `tipo`, `descricao`, `fabricante/modelo`, `rodovia`, `km`, `sentido`, `latitude`, `longitude`, `data_instalacao`, `vida_util_anos`, `intervalo_preventiva_dias`, `criticidade` (1 a 5) | Quase nunca |
| **Condição operacional (leituras)** | `estado` (online / degradado / offline), `disponibilidade_30d`, medidas do tipo (ex.: % de pixels com falha no PMV, tensão da bateria no Callbox) | Minutos a horas |
| **Ocorrências e alarmes** | data/hora, `id`, código, severidade (menor / crítico), descrição, data de normalização | Quando ocorre |
| **Manutenção** | nº da OS, `id`, tipo (corretiva / preventiva / preditiva), data de abertura e de fechamento, causa, peça trocada, técnico | Quando ocorre |

Os campos calculados (`indice_saude`, `condicao`, `tendencia`, `prioridade`, `acao`) **não são digitados**: são gerados pelo processamento a cada atualização, para que o histórico seja rastreável (sempre dá para refazer a conta a partir dos dados de origem).

Exemplo de registro (simulado):

```text
id=PMV-003  tipo=PMV  rodovia=SP-348  km=61.0  sentido=Sul  lat=-23.1302  lon=-46.9105
estado=degradado  disponibilidade_30d=92.0  alarmes_menores_30d=8  alarmes_criticos_30d=3
falhas_90d=2  dias_desde_manutencao=200  intervalo_preventiva_dias=180
idade_anos=7  vida_util_anos=10  criticidade=5
```

> Os 10 equipamentos de [`data/equipamentos.csv`](data/equipamentos.csv) e o histórico de 30 dias de [`data/historico_indice.csv`](data/historico_indice.csv) são **dados simulados**, com valores pensados para serem coerentes com o funcionamento real (ex.: disponibilidade entre 85 % e 99,9 %, preventiva a cada 180 dias). A rodovia e as coordenadas são apenas ilustrativas.

### 3.2 Estruturas de dados, busca e ordenação

| Necessidade | Estrutura escolhida | Por quê |
|---|---|---|
| Guardar todos os equipamentos | **Lista de dicionários** (cada linha do CSV vira um dicionário) | Simples, cada campo tem nome, fácil de ler e gravar em CSV |
| Achar um equipamento pelo `id` | **Busca linear** na lista (Sprint 1) → **dicionário indexado por id** na Sprint 2 | Linear é O(n) e basta para 10 itens; com milhares de ativos o dicionário acha em O(1) |
| Histórico do índice | **Dicionário `id → lista de (dia, IS)`** | Separa a série de cada equipamento, pronta para a regressão |
| Fila de manutenção | **Lista ordenada por prioridade** (insertion sort) | Mostra o algoritmo de ordenação; na prática usa-se `sorted()` do Python (Timsort, O(n log n)) |
| Equipamentos por trecho (km) | Lista ordenada por `km` + **busca binária** | Responder “o que existe entre o km 50 e 65?” em O(log n) |

**Consultar e atualizar:** uma nova leitura ou alarme **atualiza** o registro do equipamento (busca pelo `id`, troca o valor) e **acrescenta** uma linha no histórico. Nada do histórico é apagado — a OS fechada também entra como linha nova. Na Sprint 2 essas tabelas vão para um banco SQLite (consulta com `SELECT ... WHERE id = ?`).

### 3.3 Algoritmos: funções, condicionais e repetições

O experimento [`src/cma.py`](src/cma.py) usa só Python básico:

- **Funções** separam cada responsabilidade: `penalidades()`, `indice_saude()`, `classificar()`, `regressao_linear()`, `ordenar_por_prioridade()`, `buscar()`.
- **Repetições** percorrem o CSV, a lista de equipamentos e os pontos do histórico.
- **Condicionais** fazem a classificação e a escolha da ação:

```python
def classificar(eq, indice):
    if eq['estado'] == 'offline':
        return 'critico'
    if indice >= LIMITE_NORMAL:      # 70
        return 'normal'
    if indice >= LIMITE_ATENCAO:     # 40
        return 'atencao'
    return 'critico'
```

O fluxograma completo do processamento (aprofundamento B, feito como apoio à opção C):

![Fluxograma de classificação](docs/img/fluxograma_classificacao.png)

### 3.4 Aprofundamento — Opção C: Índice de Saúde de 0 a 100

**Ideia:** todo equipamento começa com 100 pontos e perde pontos por cinco sinais de desgaste. Cada penalidade tem um **teto**, para que um único problema não esconda os outros.

```
IS = 100 − (P_disp + P_alarme + P_manut + P_vida + P_falha)     (mínimo 0)
```

| Penalidade | Fórmula | Teto | Por que esse peso |
|---|---|---|---|
| **P_disp** — disponibilidade | (100 − disponibilidade_30d) × 3,5 | **35** | É o sintoma mais direto: o equipamento não serviu. 90 % de disponibilidade (≈ 72 h fora no mês) já zera esse critério |
| **P_alarme** — alarmes | 2 × menores + 5 × críticos (30 dias) | **25** | Alarme é sinal antecipado; o crítico pesa 2,5× mais que o menor |
| **P_manut** — preventiva | 15 × dias_desde_manutencao ÷ intervalo | **15** | Cresce aos poucos até a preventiva vencer |
| **P_vida** — idade | 10 × idade ÷ vida_útil | **10** | Equipamento velho falha mais, mas idade sozinha não é defeito — peso menor |
| **P_falha** — falhas recentes | 5 × falhas em 90 dias | **15** | Falha que já aconteceu tende a voltar (componente fragilizado) |

**Faixas:** IS ≥ 70 → **normal** · 40 ≤ IS < 70 → **atenção** · IS < 40 → **crítico**. Equipamento **offline** é crítico independentemente do índice.

**Por que penalidades e não uma média ponderada?** Porque fica fácil **explicar** ao gestor de onde veio a nota (“perdeu 28 pontos por disponibilidade”). Isso atende o requisito de decisão **rastreável** do desafio.

#### Aplicação em três equipamentos (conta completa)

| Penalidade | CFTV-001 (pedágio) | CFTV-014 (túnel) | PMV-003 (serra) |
|---|---|---|---|
| P_disp | (100 − 99,6) × 3,5 = **1,4** | (100 − 96,5) × 3,5 = **12,25** | (100 − 92) × 3,5 = **28,0** |
| P_alarme | 2×2 + 5×0 = **4** | 2×6 + 5×1 = **17** | 2×8 + 5×3 = 31 → teto **25** |
| P_manut | 15 × 40/180 = **3,33** | 15 × 150/180 = **12,5** | 15 × 200/180 = 16,7 → teto **15** |
| P_vida | 10 × 2/8 = **2,5** | 10 × 5/8 = **6,25** | 10 × 7/10 = **7,0** |
| P_falha | 5 × 0 = **0** | 5 × 1 = **5** | 5 × 2 = **10** |
| **Soma** | 11,2 | 53,0 | 85,0 |
| **IS** | **88,8 · normal** | **47,0 · atenção** | **15,0 · crítico** |

#### Resultado para os 10 equipamentos simulados

| ID | Tipo | km | IS | Condição |
|---|---|---|---|---|
| PMV-007 | PMV | 30,2 | 97,0 | normal |
| SCA-004 | SCA | 85,0 | 92,5 | normal |
| CFTV-001 | CFTV | 38,5 | 88,8 | normal |
| CALL-022 | Callbox | 58,8 | 81,7 | normal |
| SCA-001 | SCA | 63,4 | 70,6 | normal → **atenção** pela tendência (ver 5.3) |
| SAT-002 | SAT | 44,0 | 60,4 | atenção |
| CFTV-014 | CFTV | 52,1 | 47,0 | atenção |
| SAT-005 | SAT | 70,3 | 38,7 | crítico (offline) |
| CALL-021 | Callbox | 58,6 | 32,0 | crítico |
| PMV-003 | PMV | 61,0 | 15,0 | crítico |

**Limitações assumidas:** os pesos foram definidos pela equipe a partir do raciocínio acima, não de dados reais. Na Sprint 2 a ideia é **calibrar** os pesos com histórico de falhas (ex.: verificar se equipamentos com IS < 40 realmente falharam mais nos 30 dias seguintes).

---

## 4. Dados e indicadores do CMA

| Indicador | Cálculo | Para que serve |
|---|---|---|
| **Índice de Saúde (IS)** | Seção 3.4 | Nota única de condição, comparável entre tipos |
| **Disponibilidade** | tempo operando ÷ tempo total (30 dias) | Indicador contratual e entrada do IS |
| **MTBF** (tempo médio entre falhas) | horas de operação ÷ nº de falhas | Confiabilidade por tipo/modelo |
| **MTTR** (tempo médio de reparo) | soma do tempo de reparo ÷ nº de reparos | Eficiência da equipe e logística de peças |
| **Taxa de alarmes** | alarmes ÷ dia, separada por severidade | Sinal antecipado de degradação |
| **Preventiva em dia (%)** | ativos com preventiva no prazo ÷ total | Disciplina do plano de manutenção |
| **Tendência do IS** | inclinação da regressão linear (pontos/dia) | Mostra **para onde** o equipamento vai, não só onde está |
| **Prioridade** | (100 − IS) × criticidade ÷ 5 | Ordena a fila de atendimento (0 a 100) |
| **Backlog** | OS abertas por condição e por idade | Mostra se a equipe dá conta da demanda |

---

## 5. Frente 3 — arquitetura e inteligência de decisão

### 5.1 Aprofundamento — Opção C: arquitetura da solução

![Arquitetura do CMA](docs/img/arquitetura.png)

| Camada | Responsabilidade | Como recebe / entrega |
|---|---|---|
| **1. Fontes** | Equipamentos de campo e sistemas existentes (OS, planilhas) | Protocolos dos equipamentos e arquivos |
| **2. Aquisição** | Coletar leituras e alarmes; importar planilhas; **validar** formato (ex.: km negativo, data futura) | Sprint 2: importação de CSV · Futuro: API/SNMP/MQTT |
| **3. Armazenamento** | Guardar cadastro, leituras, alarmes e OS **sem apagar histórico** | Banco SQL (SQLite na Sprint 2) |
| **4. Processamento** | Limpar dados, tratar valores faltantes, calcular penalidades e IS | Funções Python |
| **5. Diagnóstico** | Classificar condição; calcular tendência por regressão linear | Condição + tendência por ativo |
| **6. Priorização** | Cruzar condição × criticidade, gerar ação e prioridade, ordenar a fila | Lista ordenada com justificativa |
| **7. Apresentação e ação** | Painel, alertas e geração de OS | Gestor e equipe de campo |
| **Retroalimentação** | OS fechada (causa, peça, tempo) volta ao histórico | Melhora MTBF/MTTR e a calibragem dos pesos |

### 5.2 Como combinar condição, risco de falha e criticidade

Três perguntas diferentes, três dados diferentes:

1. **Como está?** → **condição** (IS e faixa normal/atenção/crítico).
2. **Vai piorar?** → **risco de falha**, estimado pela **tendência** do IS (regressão linear) e pelos alarmes críticos recentes.
3. **Se falhar, qual o estrago?** → **criticidade operacional**, nota de 1 a 5 do **local e da função**:

| Critério de criticidade | Pontos |
|---|---|
| Base (todo equipamento) | 1 |
| Função de segurança em tempo real: detecta, avisa ou socorre (CFTV, PMV, Callbox; SCA só em trecho sujeito a neblina) | +2 |
| Local de risco (túnel, serra, ponte, curva com histórico de acidentes) | +1 |
| Sem redundância (nenhum outro equipamento cobre o mesmo trecho) | +1 |
| Alto volume de tráfego no trecho | +1 |
| **Teto** | **5** |

Exemplos com os dados simulados: câmera do túnel (CFTV-014) = 1 + 2 + 1 + 1 = **5**; PMV antes da serra (PMV-003) = 1 + 2 + 1 + 1 = **5**; callbox da serra (CALL-021, tem outro callbox no sentido oposto) = 1 + 2 + 1 = **4**; câmera de pedágio (CFTV-001, várias câmeras na praça) = 1 + 2 = **3**; laço indutivo SAT-002 (sem outro sensor) = 1 + 1 = **2**; radar SAT-005 (trecho movimentado, com sensor vizinho) = 1 + 1 = **2**.

**Prioridade** = (100 − IS) × criticidade ÷ 5 → vai de 0 a 100. Um ativo ruim em local pouco crítico pode ficar atrás de um ativo “mediano” num túnel — que é exatamente o comportamento desejado.

### 5.3 Aprofundamento — Opção A: regras de diagnóstico e priorização

![Matriz de priorização](docs/img/matriz_priorizacao.png)

| Ação | Significado | Prazo proposto pela equipe |
|---|---|---|
| **Monitorar** | Nenhuma visita extra; mantém a preventiva no calendário | Rotina |
| **Inspecionar** | Técnico verifica no próximo roteiro | Até 7 dias |
| **Programar manutenção** | Abre OS com peça e equipe definidas | Até 72 h |
| **Priorizar atendimento** | Vai para o topo da fila; aciona contingência (ex.: PMV móvel) | Até 4 h |

*(Os prazos são proposta da equipe e devem ser ajustados aos contratos e às regras da ARTESP.)*

**Regras complementares**

1. **Offline = crítico**, seja qual for o IS (equipamento parado não tem “meio termo”).
2. **Tendência:** se a inclinação do IS nos últimos 30 dias for **pior que −0,5 ponto/dia**, a condição **sobe um nível** (normal → atenção; atenção → crítico). É aqui que entra a parte **preditiva**.
3. **Empate de prioridade:** desempata pela criticidade e depois pelo IS mais baixo.
4. **Toda recomendação mostra o motivo** (penalidades + regra aplicada), para ser auditável.

**Exemplos de aplicação** (saída real de `python src/cma.py`):

| # | Ativo | IS | Condição | C | Prioridade | Ação | Por quê |
|---|---|---|---|---|---|---|---|
| 1 | PMV-003 | 15,0 | crítico | 5 | 85,0 | **Priorizar atendimento** | Pior IS em local de serra |
| 2 | CALL-021 | 32,0 | crítico | 4 | 54,4 | **Priorizar atendimento** | Callbox velho, preventiva vencida, 2 falhas |
| 3 | CFTV-014 | 47,0 | atenção | 5 | 53,0 | Programar manutenção | Túnel: atenção + criticidade alta |
| 4 | SCA-001 | 70,6 | atenção* | 5 | 29,4 | Programar manutenção | *Era normal; caiu 0,93 ponto/dia → regra 2 |
| 5 | SAT-005 | 38,7 | crítico | 2 | 24,5 | Programar manutenção | Offline, mas trecho tem sensor redundante |
| 6 | SAT-002 | 60,4 | atenção | 2 | 15,8 | Inspecionar | Atenção em local pouco crítico |
| 7 | CALL-022 | 81,7 | normal | 4 | 14,6 | Inspecionar | Normal, mas criticidade alta |
| 8 | CFTV-001 | 88,8 | normal | 3 | 6,7 | Monitorar | — |
| 9 | SCA-004 | 92,5 | normal | 2 | 3,0 | Monitorar | — |
| 10 | PMV-007 | 97,0 | normal | 3 | 1,8 | Monitorar | — |

**Caso SCA-001 (o exemplo preditivo):** pela nota de hoje (70,6) a estação de serra estaria “normal”. Mas a regressão linear dos últimos 30 dias dá **IS ≈ 98,5 − 0,93 × dia**: o sensor está se degradando (desvio de calibração). Mantido o ritmo, chega a 40 (crítico) em cerca de **33 dias** — provavelmente em época de neblina. A regra 2 antecipa a manutenção **antes** da falha. Uma lista simples de alarmes nunca mostraria isso.

---

## 6. Painel operacional

![Protótipo do painel](docs/img/painel_prototipo.png)

*Protótipo estático gerado por [`src/gerar_diagramas.py`](src/gerar_diagramas.py) com os dados simulados. Na Sprint 2 ele vira painel interativo.*

| Área do painel | Visualização | Pergunta que responde |
|---|---|---|
| **Cartões (KPIs)** | Nº de ativos, IS médio, quantidade em atenção e crítica | Como está a rodovia hoje? |
| **Mapa dos ativos** | Pontos na rodovia; cor = condição, tamanho = criticidade | Onde estão os problemas? Há concentração num trecho? |
| **Comparação do IS** | Barras ordenadas com linhas em 40 e 70 | Quais estão piores? |
| **Tendências** | Linha do IS em 30 dias + reta de regressão projetada | Quem está piorando e quando vai cruzar o limite? |
| **Fila de manutenção** | Tabela ordenada por prioridade, com ação | O que fazer primeiro? |

**Funcionalidades previstas:** filtros por tipo, rodovia, trecho de km e condição; clicar num ativo abre o histórico (alarmes, OS, penalidades que formaram o IS); alerta automático quando um ativo entra em “crítico”; botão para gerar OS; exportar a fila em CSV.

---

## 7. Papel da análise computacional e da IA

| Etapa | Técnica | Status |
|---|---|---|
| Organizar dados dispersos | Estruturas de dados, validação, banco SQL | Proposta (Sprint 2) |
| Medir a condição | **Modelo matemático** (IS por penalidades) | Feito em `src/cma.py` |
| Decidir a ação | **Regras explícitas** (matriz condição × criticidade) | Feito em `src/cma.py` |
| Prever degradação | **Regressão linear simples** do IS no tempo | Feito em `src/cma.py` |
| Detectar comportamento estranho | Detecção de anomalias (ex.: z-score da contagem do SAT comparada à faixa vizinha) | Sprint 2/3 |
| Aprender com o histórico | Classificador (ex.: árvore de decisão) para estimar probabilidade de falha em 30 dias | Quando houver histórico suficiente |
| Visão computacional | Análise de vídeo do CFTV (veículo parado, fila) — a Motiva já usa câmeras com IA no CCO | Fora do escopo do CMA, mas é fonte de dados |

**Posição da equipe:** começamos com **regras e matemática simples** de propósito. Num serviço de segurança, o gestor precisa saber **por que** um equipamento foi priorizado; um modelo “caixa-preta” treinado com poucos dados seria menos confiável que regras claras. A IA (aprendizado de máquina) entra depois, quando o próprio CMA tiver acumulado histórico de falhas reais — e sempre como **apoio**: a decisão final continua com o gestor.

---

## 8. Plano da Sprint 02

### Funcionalidades

1. Banco **SQLite** com as tabelas `ativos`, `leituras`, `alarmes`, `ordens_servico`.
2. **Importação de CSV** com validação (campos obrigatórios, tipos, valores fora da faixa).
3. Módulo de cálculo (IS, condição, tendência, prioridade) reaproveitando `src/cma.py`, com **testes** para cada regra.
4. **Gerador de dados simulados** com degradação gradual e falhas aleatórias (para testar o modelo com centenas de ativos).
5. **Painel interativo** com mapa, ranking, tendências, fila e filtros.
6. Cadastro e fechamento de **OS** (alimenta o histórico).
7. **Calibração** inicial dos pesos do IS com os dados simulados.

### Sequência de implementação

| Ordem | Entrega | Depende de |
|---|---|---|
| 1 | Modelo do banco + importação de CSV | — |
| 2 | Gerador de dados simulados | 1 |
| 3 | Módulo de cálculo + testes | 1, 2 |
| 4 | Painel (KPIs, ranking, fila) | 3 |
| 5 | Mapa e gráficos de tendência | 4 |
| 6 | Cadastro de OS + retroalimentação | 1, 4 |
| 7 | Calibração dos pesos e documentação | 3, 6 |

### Tecnologias escolhidas (planejadas para a Sprint 2)

O experimento da Sprint 1 usa só Python básico (`csv`) e `matplotlib` para as imagens. As ferramentas abaixo entram a partir da Sprint 2.

| Tecnologia | Uso | Justificativa |
|---|---|---|
| **Python 3** | Toda a lógica | Linguagem do curso; boa para dados |
| **pandas** | Leitura, limpeza e agregação | Padrão para tabelas em Python |
| **SQLite** (`sqlite3`) | Banco de dados | Já vem com o Python, sem servidor; dá para migrar para PostgreSQL depois |
| **Streamlit** + **Plotly** | Painel interativo, mapa e gráficos | Painel web em Python puro, rápido de construir |
| **NumPy / scikit-learn** | Regressão linear e, depois, modelos de classificação | Confere o cálculo manual e prepara a etapa de IA |
| **pytest** | Testes das regras | Garante que a classificação não mude sem querer |
| **Git + GitHub** | Versionamento e entrega | Exigido no Challenge |

---

## 9. Estrutura do repositório e como rodar

```
CHALLENGE-MOTIVA-CMA/
├── README.md                     ← este documento
├── data/
│   ├── equipamentos.csv          ← 10 ativos simulados (cadastro + condição)
│   └── historico_indice.csv      ← IS diário de 3 ativos (30 dias)
├── docs/
│   ├── img/                      ← diagramas e protótipo do painel (PNG)
│   └── uso_ia.md                 ← registro do uso de IA
├── src/
│   ├── cma.py                    ← índice de saúde, classificação, regras, regressão, ordenação
│   └── gerar_diagramas.py        ← gera as imagens de docs/img
└── tests/
    └── test_cma.py               ← 15 testes automáticos das regras (unittest)
```

A Sprint 1 não exige código; o `src/` é um **experimento** para provar que o modelo e as regras funcionam com os dados simulados. O núcleo da proposta está em `cma.py`; o `gerar_diagramas.py` é só apoio visual (desenha as figuras deste README). A saída de `cma.py` mostra, para cada ativo, a **maior penalidade** e as regras especiais aplicadas (coluna MOTIVO), que é a justificativa rastreável descrita na seção 5.3.

```bash
python src/cma.py                                   # imprime a fila de manutenção
python -m unittest discover tests -v                # roda os testes (não precisa instalar nada)
pip install matplotlib                              # só para as imagens
python src/gerar_diagramas.py                       # recria as imagens de docs/img
```

---

## 10. Uso de IA neste trabalho

Conforme permitido pelo Challenge, foi usada IA generativa (Claude, da Anthropic) como apoio para pesquisar referências, organizar a estrutura do documento, revisar o texto e gerar os diagramas; o código experimental também passou por uma revisão com o Codex (OpenAI). O registro detalhado está em [`docs/uso_ia.md`](docs/uso_ia.md). As fontes foram conferidas nos links da seção 11, e o integrante revisou os critérios, pesos e regras e é capaz de explicá-los.

---

## 11. Referências

1. ARTESP. **Especificações técnicas da SUROD/GEFOR** (dados abertos): metodologia de inspeção de estado operacional de equipamentos — CFTV, PMV, SAT, estação meteorológica, call box. Disponível em: <https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b>. Documentos consultados: [ET equipamentos (FIS-EQP)](https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/0f3170bf-d238-4180-9166-c71410993b75/download/et-surod-gefor-fis-eqp.pdf), [ET CFTV](https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/10398f1e-965c-41a9-9034-4ac47798c2ab/download/et-surod-gefor-s-eqp-cftv.pdf), [ET PMV](https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/568bd409-e7aa-4092-83d8-03acd7c8bb90/download/et-surod-gefor-s-eqp-pmv.pdf), [ET SAT](https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/01bc6044-0365-4f77-aa79-028a9f4fecb8/download/et-surod-gefor-s-tra-sat.pdf), [ET indicadores (C-IMP)](https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/a59201c5-2384-4c01-b59a-609ddf08dccc/download/et-surod-gefor-c-imp.pdf). Acesso em: 28 nov. 2026.
2. MOTIVA. **Sobre o grupo.** Disponível em: <https://www.motiva.com.br/en/about-the-group/>. Acesso em: 28 nov. 2026.
3. MOTIVA RODOVIAS. **Serviços das concessionárias (Call box, CCO).** Disponível em: <https://rodovias.motiva.com.br/spvias/servicos/>. Acesso em: 28 nov. 2026.
4. CNN BRASIL. **Tecnologia e resiliência garantem segurança nas estradas** (conteúdo de marca sobre o CCO da Motiva com câmeras e IA). Disponível em: <https://www.cnnbrasil.com.br/branded-content/nacional/tecnologia-e-resiliencia-garantem-seguranca-nas-estradas/>. Acesso em: 28 nov. 2026.
5. NEOFEED. **A CCR agora é Motiva, mas isso vai além de um rebranding.** Disponível em: <https://neofeed.com.br/brand-stories/apresentado-por-motiva/a-ccr-agora-e-motiva-mas-isso-vai-alem-de-um-rebranding>. Acesso em: 28 nov. 2026.
6. ABNT. **NBR 5462: Confiabilidade e mantenabilidade.** Rio de Janeiro: ABNT, 1994. (Consultada por fontes secundárias: [FM2S](https://www.fm2s.com.br/blog/nbr-5462) e [material da USP](https://edisciplinas.usp.br/pluginfile.php/9020290/mod_resource/content/2/LOQ4263%20-Aula%20I.pdf).)
7. ISO. **ISO 55000:2024 — Asset management: vocabulary, overview and principles.** Disponível em: <https://www.iso.org/standard/83053.html>. Acesso em: 28 nov. 2026.
8. PYTHON SOFTWARE FOUNDATION. **Documentação do Python 3: módulo `csv`, ordenação (`sorted`) e `statistics`.** Disponível em: <https://docs.python.org/3/>. Acesso em: 28 nov. 2026.
9. Materiais das disciplinas da FIAP (algoritmos, estruturas de dados, modelagem matemática e regressão linear simples) e apresentação oficial do Challenge 2026.2 — Motiva.
