# TFC 2026/27 – Deteção de crises epiléticas em EEG (CHB-MIT)

Trabalho Final de Curso (individual) – Universidade Lusófona, DEISI.
Autor: Rodrigo Nascimento (a22403960)

## Objetivo
Analisar sinais EEG do dataset **CHB-MIT** e treinar um modelo de IA que, dado um ficheiro EEG,
indique se ocorreu (ou vai ocorrer) uma crise epilética.

Base de trabalho:
- Tese de mestrado de Maria Teresa Santos (NOVA IMS, 2025)
- Artigo arXiv 2601.21170v3, "The Powers of Precision" (potências da covariância C^β + CNN+LSTM)

## Estrutura do repositório
```
TFC/
├── notebooks/                    análise dos dados, 24 pacientes (correr por esta ordem)
│   ├── 04_mi_canais.ipynb            seleção de canais por informação mútua (comparação com a tese)
│   ├── 05_metricas.ipynb             21 métricas: qual separa melhor crise de não crise
│   ├── 06_preictal_metricas.ipynb    previsão: alguma métrica muda antes da crise?
│   ├── 07_metrica_aprendida.ipynb    métrica criada: combinação aprendida das 21 métricas
│   ├── tfc_eeg.py                    funções comuns (ler .edf, filtrar, métricas, gráficos)
│   ├── calcular_dados.py             calcula as métricas de todos os pacientes e guarda em dados/
│   ├── figuras/                      gráficos (pontos_por_metrica/, sinais_por_paciente/ e resumos)
│   └── dados/                        resultados em CSV (não vão para o Git; recalculam-se)
├── exercicios/                   exercício de marcar crises à mão e comparar com a realidade
│   ├── marcar_crises.ipynb
│   ├── figuras/                  gráficos gerados (um por tentativa)
│   └── resultados.csv            registo das tentativas
├── docs/
│   ├── progresso.md              registo semanal de progresso
│   ├── notas_orientador.md       resumo dos resultados e perguntas para o orientador
│   ├── uso_ia.md                 registo de utilização de IA (Anexo E)
│   └── reunioes/                 atas das reuniões com o orientador
├── chb01/ ... chb24/             dados (só os ficheiros -summary.txt estão no Git)
├── requirements.txt
└── .gitignore
```

## Gestão do projeto
Registo de atividades, cronograma (timeline) e requisitos no Notion: https://app.notion.com/p/40553d77437881dc9082db0640dc2735

## Instalação
Requer Python 3.12 (o 3.14 ainda não tem TensorFlow).
```
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Dados
Os ficheiros `.edf` **não** estão no repositório (são grandes). Descarregar os pacientes de
https://physionet.org/content/chbmit/1.0.0/ e colocar cada um na sua pasta (`chb01/` a `chb24/`).

## Como correr
Abrir os notebooks no VS Code, escolher o kernel `.venv` e executar as células por ordem.
Os notebooks 04 a 07 usam todos os pacientes que estiverem na pasta. A primeira vez calculam as métricas de todos os
ficheiros (cerca de 20 minutos para os 24 pacientes) e guardam-nas em `notebooks/dados/`; depois correm em segundos.
Também se pode fazer esse cálculo à parte: `cd notebooks` e `python calcular_dados.py`.
O exercício está descrito em `exercicios/README.md`.
