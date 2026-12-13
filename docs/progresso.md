# Registo de progresso

## Semana de 26/10/2026
- Ambiente preparado: Python 3.12, `.venv`, MNE 1.13.2 e restantes dependências.
- Exploração do paciente chb01 (42 ficheiros EDF, 7 com crises) e leitura do `chb01-summary.txt`.
- Primeiro gráfico EEG do `chb01_03.edf` com a crise assinalada.
- Repositório criado no GitHub, `.gitignore` corrigido (sem .edf nem .venv) e primeiro push.
- Repositório reorganizado em `notebooks/`, `exercicios/` e `docs/`; README escrito.
- Criada a página de gestão do projeto no Notion (atividades, timeline e requisitos): https://poised-flier-3f8.notion.site/TFC-Epilepsia-CHB-MIT-40553d77437881dc9082db0640dc2735
- Criado o exercício `exercicios/marcar_crises.ipynb` (marcar crises à mão e comparar com a realidade).

- Exercício de marcar crises à mão, 17 tentativas (26–27/10/2026, `exercicios/resultados.csv`): 11 janelas com crise e 6 sem crise. Resultado: 10 acertos (IoU ≥ 0,5), 1 acerto parcial, nenhuma crise falhada, 5 respostas certas sem crise e 1 falso alarme (chb01_09). IoU médio nas janelas com crise: 0,78 (0,68 no primeiro dia e 0,84 no segundo). Os ficheiros chb01_04 e chb01_21 saíram 3 vezes cada, por isso parte do acerto pode dever-se a memória do ficheiro.
- Canais do exercício alinhados com a Tabela 2 da tese (paciente 1: F7-T7, FT9-FT10, F8-T8, FP1-F7): acrescentados F8-T8 e FT9-FT10.
- A tese (secção 3.2.3) refere que as crises são difíceis de identificar a olho nu nos sinais em bruto, o que justifica a engenharia de características e o modelo.

### O que distingue uma crise (observações do exercício)
- Canais: os dois últimos do gráfico, F8-T8 e FT9-FT10, costumam mostrar a mudança primeiro ou com mais clareza.
- Amplitude: durante a crise o sinal tem mais amplitude do que no resto da janela.
- Início e fim: o início da crise é mais fácil de marcar do que o fim.
- Falso alarme no chb01_09 (tentativa 4): erro nas primeiras tentativas. Vi alguma amplitude e assumi logo que era uma crise, sem confirmar se havia mudança de padrão em vários canais.

## Semana de 09/11/2026
- Tarefa da reunião N3, com o chb01, o chb02 e o chb03: amplitude média e comprimento da curva por intervalo de 20 s e por canal, com gráficos de pontos. A amplitude média sobe muito nas crises (AUROC de 0,99), mas há intervalos normais com amplitude elevada (artefactos).
- O melhor canal depende do paciente. Nos ficheiros há 23 canais, mas só 21 são distintos (o T8-P8 aparece duas vezes e o P7-T7 é o T7-P7 com o sinal trocado).
- Primeira análise dos 10 minutos antes das crises e teste com dois resumos da covariância entre canais (correlação média e peso do 1.º componente): sem alterações claras antes das crises, e a covariância não superou a amplitude.

## Semana de 16/11/2026
- Dados dos 24 pacientes (`calcular_dados.py`): filtro Butterworth 0,5–30 Hz de 4.ª ordem e intervalos de 20 s; 286 ficheiros, cerca de 425 h e 180 das 198 crises; 540 intervalos de crise (0,7 %).
- Notebook 04: canais escolhidos pela informação mútua; 87 dos 112 canais escolhidos coincidem com os da tese (78 %).
- Notebook 05: comparação de 21 métricas; a melhor é a potência teta (mediana de 1,4 % de falsos alarmes com os 6 canais de maior MI).
- Notebook 06: nenhuma das métricas mostrou alterações claras nos 10 minutos anteriores às crises (AUROC mediana de 0,59, contra 0,99 na deteção).
- Notebook 07: combinação aprendida das 21 métricas.
- 19/11: o ficheiro chb17b_69 tem o sinal a zero a partir dos 1480 s; os 105 intervalos sem sinal foram retirados e as análises refeitas.

## Semana de 30/11/2026
- Método de escolha dos canais de cada paciente: informação mútua, mistura de duas gaussianas e escolha pela potência teta (3 a 5 canais). Mediana de 0,5 % de falsos alarmes, e 1,1 % em ficheiros não usados para escolher os canais.
- Documentos de apoio em `docs/`: o método de escolha dos canais e a potência teta (o que é e como se calcula). Gráficos do sinal dos canais escolhidos à volta das crises para os 24 pacientes.
- O foco do trabalho passou da previsão para a deteção.

## Semana de 07/12/2026
- Relatório da 1.ª entrega intercalar (template DEISI de Ciência de Dados), revisto com as correções do orientador.
- Notebook 08: seleção automática dos canais de cada paciente e comparação com outras formas de os escolher.

## Próximos passos
- Construir e avaliar o modelo LSTM, com as métricas dos canais escolhidos (2.º semestre).
- Avaliar sempre em ficheiros, ou pacientes, não usados no treino nem na escolha dos canais, e comparar com o modelo de referência (limiar na potência teta).
- Estudar os pacientes difíceis (chb06, chb12 e chb13) e o efeito dos artefactos.
- Analisar o chb16, cujas crises duram menos de 10 segundos, com intervalos mais curtos ou outra regra de marcação dos intervalos.
- Comparar os resultados com os da tese de base e de outros trabalhos.
