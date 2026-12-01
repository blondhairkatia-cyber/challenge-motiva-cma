# Registro do uso de IA — Sprint 1

O Challenge permite e incentiva o uso de IA como apoio. Este arquivo registra como ela foi usada.

**Ferramenta:** Claude (Anthropic), via Claude Code.

| Etapa | O que a IA fez | O que o integrante fez |
|---|---|---|
| Pesquisa | Buscou referências (ARTESP, Motiva, NBR 5462, ISO 55000) | Conferir os links e ler as partes usadas |
| Estrutura do README | Propôs a organização em seções seguindo o enunciado | Escolher as opções de aprofundamento (1C, 2C, 3A e 3C) |
| Modelo do Índice de Saúde e regras | Propôs as penalidades, pesos, faixas e a matriz de decisão | Revisar, entender e conseguir explicar cada peso e regra *(marcar quando feito)* |
| Dados simulados | Criou os 10 equipamentos e o histórico de 30 dias | Conferir se os valores fazem sentido |
| Código experimental (`src/`) | Escreveu `cma.py` e `gerar_diagramas.py` | Rodar, ler e explicar o código *(marcar quando feito)* |
| Diagramas | Gerados por código (matplotlib) | Conferir se representam a proposta |

**Compromisso:** os critérios e a arquitetura só ficam no trabalho se o integrante conseguir justificá-los. O que for alterado depois da revisão deve ser anotado aqui.

## Alterações depois da revisão

| Data | O que mudou | Por quê |
|---|---|---|
| 01/12/2026 | `cma.py`: validação dos dados lidos (vida útil e intervalo de preventiva maiores que zero, disponibilidade entre 0 e 100) e proteção da regressão com menos de 2 pontos | Revisão do código com IA (Codex, da OpenAI): o programa quebrava com dado inválido |
| 01/12/2026 | `cma.py`: desempate da fila (criticidade, depois IS mais baixo) e coluna MOTIVO na saída | Implementar as regras 3 e 4 da seção 5.3, que estavam só no texto |
| 01/12/2026 | Prioridade continua (100 − IS) × criticidade ÷ 5; a tendência age pela condição (regra 2) | Manter a conta simples de explicar; a regra 2 já muda a ação do SCA-001 |
| 01/12/2026 | README: nota de que pandas, SQLite e Streamlit são planejados para a Sprint 2 | Deixar claro o que já existe e o que é plano |
| 01/12/2026 | `tests/test_cma.py`: 15 testes (faixas do IS, tetos das penalidades, offline, regressão, tendência, desempate da fila, linha inválida no CSV) | Provar que as regras do README são as mesmas do código e não quebrar nada na Sprint 2 |
