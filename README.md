# TFC 2026/27 – Deteção de crises epiléticas em EEG com seleção automática de canais

Trabalho Final de Curso (individual) – Universidade Lusófona, DEISI.
TFC DEISI2297 «Predicting the Unexpected: AI for Complex Systems».
Autor: Rodrigo Nascimento (a22403960) · Orientador: Professor Augusto Almeida Santos

## Objetivo
Detetar automaticamente crises epiléticas em sinais de EEG do dataset **CHB-MIT**: dado o EEG de um paciente, indicar
em cada intervalo de 20 segundos se há uma crise. São escolhidos os canais mais informativos de cada paciente e calculadas
métricas do sinal em cada intervalo, que no 2.º semestre serão a entrada de um modelo LSTM.

A proposta inicial incluía a previsão (antecipar uma crise antes de começar). No notebook 06, nenhuma das métricas
mostrou alterações claras nos 10 minutos anteriores às crises (AUROC mediana de 0,59, contra 0,99 na deteção), pelo que
o foco passou para a deteção.

Base de trabalho:
- Dissertação de mestrado de Teresa Santos (NOVA IMS, 2025): informação mútua para escolher 4 a 6 canais por paciente,
  potências da matriz de covariância e rede CNN+LSTM
- Preprint arXiv 2601.21170v3: potências da matriz de covariância (ou de precisão) e um classificador

## Estrutura do repositório
```
TFC/
├── notebooks/                    análise dos dados, 24 pacientes (correr por esta ordem)
│   ├── 04_mi_canais.ipynb            informação mútua por canal (comparação com a tese)
│   ├── 05_metricas.ipynb             21 métricas: qual separa melhor crise de não crise
│   ├── 06_preictal_metricas.ipynb    previsão: alguma métrica muda antes da crise?
│   ├── 07_metrica_aprendida.ipynb    métrica criada: combinação aprendida das 21 métricas
│   ├── 08_selecao_canais.ipynb       seleção automática dos canais de cada paciente (MI + mistura de gaussianas)
│   ├── tfc_eeg.py                    funções comuns (ler .edf, filtrar, métricas, gráficos)
│   ├── calcular_dados.py             calcula as métricas de todos os pacientes e guarda em dados/
│   ├── figuras/                      gráficos gerados pelos notebooks (não vão para o Git)
│   └── dados/                        resultados em CSV (não vão para o Git; recalculam-se)
├── exercicios/                   exercício de marcar crises à mão e comparar com a realidade
│   ├── marcar_crises.ipynb
│   ├── figuras/                  gráficos das 17 tentativas
│   └── resultados.csv            registo das tentativas
├── docs/
│   ├── progresso.md              registo semanal de progresso
│   ├── notas_orientador.md       resumo dos resultados e perguntas para o orientador
│   ├── Método de escolha dos canais por paciente.pdf
│   ├── Potência teta o que é e como se calcula.docx
│   └── reunioes/                 atas das reuniões com o orientador
├── chbmit/ chb01/ ... chb24/     dados do CHB-MIT (não vão para o Git; descarregar do PhysioNet)
├── requirements.txt
└── .gitignore
```
Os notebooks começam no 04: os 01 a 03 (primeiras análises, só com o chb01, o chb02 e o chb03) foram retirados,
porque os 04 a 08 os substituem com os 24 pacientes.

## Gestão do projeto
Registo de atividades, cronograma (timeline) e requisitos no Notion: https://poised-flier-3f8.notion.site/TFC-Epilepsia-CHB-MIT-40553d77437881dc9082db0640dc2735

## Instalação
Requer Python 3.12 (o 3.14 ainda não tem TensorFlow).
```
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Dados
Os ficheiros `.edf` **não** estão no repositório (são grandes). Descarregar os pacientes de
https://physionet.org/content/chbmit/1.0.0/ e colocar cada um na sua pasta, dentro de `chbmit/` (`chbmit/chb01/` a `chbmit/chb24/`).

## Como correr
Abrir os notebooks no VS Code, escolher o kernel `.venv` e executar as células por ordem.
Os notebooks 04 a 08 usam todos os pacientes que estiverem na pasta. A primeira vez calculam as métricas de todos os
ficheiros (cerca de 20 minutos para os 24 pacientes) e guardam-nas em `notebooks/dados/`; depois correm em segundos.
Também se pode fazer esse cálculo à parte: `cd notebooks` e `python calcular_dados.py`.
O notebook 08 guarda os canais escolhidos para cada paciente em `notebooks/dados/canais_escolhidos.csv`.
O exercício está descrito em `exercicios/README.md`.
