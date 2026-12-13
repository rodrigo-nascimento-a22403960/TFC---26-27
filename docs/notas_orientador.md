# Notas para o orientador (atualizado a 16/11/2026)

> Notas de novembro, anteriores ao método final de escolha dos canais (secção 5.5 do relatório e notebook `08_selecao_canais.ipynb`).

## Dados usados
- CHB-MIT, os 24 pacientes. Por paciente: todos os ficheiros com crise e 7 ficheiros sem crise.
  No total 286 ficheiros, 425 horas e 180 das 198 crises do dataset.
- Ficaram de fora os ficheiros sem os 21 canais habituais (montagens diferentes) e dois ficheiros do chb18 que não estão na pasta.
- Sinal filtrado com Butterworth 0,5–30 Hz de 4.ª ordem (como na tese), intervalos de 20 s.
  Um intervalo conta como crise se mais de metade estiver dentro de uma crise (540 intervalos de crise, 0,7 % do total).
  O chb16 não tem nenhum intervalo de crise, porque as crises dele duram menos de 10 s.
- 21 canais distintos: nos ficheiros há 23, mas o T8-P8 aparece duas vezes e o P7-T7 é o T7-P7 invertido.

## 1. Seleção de canais por informação mútua (notebook 04)
- MI entre o sinal de cada canal e crise/não crise, por paciente; ficam os 6 canais com maior MI.
- Comparação com a Tabela 2 da tese: 87 de 112 canais iguais (78 %) quando se escolhe o mesmo número de canais,
  e 98 de 112 (88 %) dos canais da tese estão entre os nossos 6. Ao acaso seriam cerca de 22 %.
- Os canais dependem do paciente. Nenhum canal é escolhido em todos; os mais frequentes são C3-P3 (12 pacientes),
  P3-O1 e T7-P7 (11), P7-O1 e F3-C3 (10).
- A MI calculada sobre a variância por intervalo não serve para ordenar canais (dá muitos empates),
  porque a variância de quase todos os canais sobe na crise.

## 2. Qual a métrica mais eficaz para detetar a crise (notebook 05)
- 21 métricas nos canais escolhidos, avaliadas em 23 pacientes pelos falsos alarmes quando se apanham 90 % dos intervalos de crise.
- A melhor é a potência na banda teta (4–8 Hz): mediana de 1,4 % de falsos alarmes, abaixo de 5 % em 17 dos 23 pacientes,
  e é a melhor métrica em 11 pacientes.
- Seguem-se amplitude média (2,6 %), variância (2,9 %) e comprimento da curva (3,1 %).
- As 9 melhores são todas métricas de "tamanho" do sinal. As de forma e complexidade (entropias, Hjorth, cruzamentos por zero,
  curtose, assimetria, frações de banda) têm 45 % ou mais de falsos alarmes e mudam de sentido conforme o paciente.
- Pacientes difíceis: no chb06 e no chb12 nenhuma métrica fica abaixo de 10 % de falsos alarmes; no chb04 só a potência delta funciona.

## 2b. Métrica criada: combinação aprendida das 21 métricas (notebook 07)
- Um pequeno modelo de árvores junta as 21 métricas do intervalo e dos dois vizinhos numa pontuação.
  Cada paciente é avaliado por um modelo treinado só com os outros 22 (validação "deixar um paciente de fora").
- Falsos alarmes: mediana 1,5 % (igual à potência teta, 1,4 %), mas média 4,6 % contra 13,8 % e pior paciente 40 % contra 84 %.
  Ganha em 15 dos 23 pacientes; o ganho é grande nos difíceis (chb04 de 84 % para 5 %, chb12 de 82 % para 11 %, chb13 de 62 % para 12 %).
- Com no máximo 1 alarme falso por hora apanha 131 das 172 crises (76 %), contra 116 (67 %) da potência teta.
- O que mais usa: comprimento da curva, potência teta, curtose, entropia de permutação e fração alfa.

## 3. Previsão: alguma métrica muda antes da crise? (notebook 06)
- Pré-ictal = 10 min antes do início; normal = ficheiros sem crise; 23 pacientes, 123 crises com registo suficiente antes.
- Nenhuma métrica separa o pré-ictal do normal: a melhor AUROC mediana é 0,59 (fração beta), contra 0,99 na deteção.
- No teste por crise, no máximo 17 % das crises ficam fora do normal (esperado por acaso: 10 %),
  o que não resiste à correção por se terem testado 21 métricas.
- Há uma tendência fraca: as métricas de frequência alta (fração beta, cruzamentos por zero, frequência-limite) estão ligeiramente
  acima do normal em cerca de 17 dos 23 pacientes. Mas o desvio é constante nos 30 min antes da crise, não aumenta ao aproximar-se dela,
  e pode vir da forma como se normaliza por ficheiro.
- A potência teta, a melhor para detetar, só sai do normal no instante da crise.

## 4. Análises anteriores (só chb01, chb02 e chb03; notebooks retirados a 01/12/2026, ultrapassados pelos 04 a 07)
- Amplitude média e comprimento da curva por intervalo e por canal, com gráficos de pontos (tarefa da reunião N3).
- Covariância entre os 21 canais (correlação média e peso do 1.º componente): não supera a amplitude e não mostra sinal pré-ictal.

## O que li na tese da Teresa
- "Blueprints" = padrão de ligações entre regiões do cérebro que caracteriza a crise (as potências da covariância tentam captá-lo).
- A covariância da tese é calculada só nos 4 a 6 canais escolhidos pela MI; a nossa usou 21.
- A tese é de deteção; não analisa o período pré-ictal.

## Limitações
- Os canais são escolhidos e as métricas avaliadas nos mesmos dados (não há conjunto de teste separado).
- Cada valor é comparado com a mediana do seu ficheiro inteiro; em tempo real só se conheceria o passado.
- Os artefactos não foram retirados.
- As métricas são de um canal de cada vez; falta testar as ligações entre canais (covariância) nos canais escolhidos.

## Perguntas para o orientador
1. A divisão treino/teste deve ser por ficheiro ou por crise, em vez de por janela?
2. Como a previsão com métricas simples não mostra sinal, o caminho é a covariância nos canais escolhidos (os "blueprints")?
3. Que janela pré-ictal usar, tendo em conta que os ficheiros têm 1 hora?
4. Como tratar os artefactos e os pacientes difíceis (chb04, chb06, chb12)?

## Correção feita a 19/11/2026
- O ficheiro chb17b_69 tem o sinal a zero a partir dos 1480 s. Esses 105 intervalos foram retirados e a normalização
  passou a ter um valor mínimo para a dispersão. Os números acima já são os corrigidos.

## Nota técnica
- Os notebooks 04, 05 e 06 usam o módulo `notebooks/tfc_eeg.py`, que lê os `.edf` e calcula tudo só com numpy.
  A leitura dá exatamente os mesmos valores que o MNE e o filtro coincide com o Butterworth do MNE (correlação 0,999998).
