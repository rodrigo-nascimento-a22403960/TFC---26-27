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
├── notebooks/            exploração e análise dos dados
│   ├── explorar.ipynb
│   └── analise_eeg.ipynb
├── exercicios/           exercício de marcar crises à mão e comparar com a realidade
│   ├── marcar_crises.ipynb
│   ├── figuras/          gráficos gerados (um por tentativa)
│   └── resultados.csv    registo das tentativas (criado ao correr o exercício)
├── docs/
│   ├── progresso.md      registo semanal de progresso
│   ├── uso_ia.md         registo de utilização de IA (Anexo E)
│   └── reunioes/         atas das reuniões com o orientador
├── chb01/                dados (só o chb01-summary.txt está no Git)
├── requirements.txt
└── .gitignore
```

## Instalação
Requer Python 3.12 (o 3.14 ainda não tem TensorFlow).
```
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Dados
Os ficheiros `.edf` **não** estão no repositório (são grandes). Descarregar o paciente chb01 de
https://physionet.org/content/chbmit/1.0.0/chb01/ e colocar na pasta `chb01/`.

## Como correr
Abrir os notebooks no VS Code, escolher o kernel `.venv` e executar as células por ordem.
O exercício está descrito em `exercicios/README.md`.
