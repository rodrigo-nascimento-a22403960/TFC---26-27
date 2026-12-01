# Registo de progresso

## Semana de 26/10/2026
- Ambiente preparado: Python 3.12, `.venv`, MNE 1.13.2 e restantes dependências.
- Exploração do paciente chb01 (42 ficheiros EDF, 7 com crises) e leitura do `chb01-summary.txt`.
- Primeiro gráfico EEG do `chb01_03.edf` com a crise assinalada.
- Repositório criado no GitHub, `.gitignore` corrigido (sem .edf nem .venv) e primeiro push.
- Repositório reorganizado em `notebooks/`, `exercicios/` e `docs/`; README escrito.
- Criada a página de gestão do projeto no Notion (atividades, timeline e requisitos): https://app.notion.com/p/40553d77437881dc9082db0640dc2735
- Criado o exercício `exercicios/marcar_crises.ipynb` (marcar crises à mão e comparar com a realidade).

- Exercício de marcar crises à mão, 15 tentativas (26–27/10/2026, `exercicios/resultados.csv`): 10 janelas com crise e 5 sem crise. Resultado: 9 acertos (IoU ≥ 0,5), 1 acerto parcial, 4 corretos sem crise e 1 falso alarme (chb01_09). Nenhuma crise falhada. IoU médio nas janelas com crise: 0,77 (0,74 na primeira metade, 0,80 na segunda). Os ficheiros chb01_04 e chb01_21 saíram 3 vezes cada, por isso parte do acerto pode dever-se a memória do ficheiro.
- Canais do exercício alinhados com a Tabela 2 da tese (paciente 1: F7-T7, FT9-FT10, F8-T8, FP1-F7): acrescentados F8-T8 e FT9-FT10.
- A tese (secção 3.2.3) refere que as crises são difíceis de identificar a olho nu nos sinais em bruto, o que justifica a engenharia de características e o modelo.

### O que distingue uma crise (observações do exercício)
- Canais: os dois últimos do gráfico, F8-T8 e FT9-FT10, costumam mostrar a mudança primeiro ou com mais clareza.
- Amplitude: durante a crise o sinal tem mais amplitude do que no resto da janela.
- Início e fim: o início da crise é mais fácil de marcar do que o fim.
- Falso alarme no chb01_09 (tentativa 4): erro nas primeiras tentativas. Vi alguma amplitude e assumi logo que era uma crise, sem confirmar se havia mudança de padrão em vários canais.

## Próximos passos
- Fazer o exercício regularmente e analisar a evolução do IoU.
- Estudar o pipeline da tese/artigo (filtro 0,5–30 Hz, janelas com sobreposição, covariância^β).
- Preencher as datas das reuniões no Notion e partilhar a página com o orientador.
- Preparar o relatório intercalar (entrega ao orientador ~6/12, entrega 13/12/2026).
