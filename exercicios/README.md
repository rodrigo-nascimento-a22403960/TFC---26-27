# Exercício: marcar crises à mão

Objetivo: treinar o olho para reconhecer crises epiléticas em EEG antes de as automatizar.

## Como funciona (`marcar_crises.ipynb`)
1. **Gerar desafio** – `desafio()` escolhe um ficheiro e uma janela de 240 s aleatórios
   (cerca de 70 % com crise, 30 % sem), sem mostrar a marcação real.
2. **Palpite** – definir `palpite = (inicio_s, fim_s)` em segundos, ou `None` se achares que não há crise.
3. **Correção** – `revelar(palpite)` mostra a crise real (vermelho) e o palpite (azul), calcula o IoU,
   guarda a figura em `figuras/tentativa_NNN.png` e acrescenta uma linha a `resultados.csv`.
4. **Evolução** – `resumo()` mostra o número de tentativas, taxa de acerto, IoU médio e falsos alarmes.

## Classificação
- acerto: IoU ≥ 0,5
- acerto parcial: há sobreposição, mas IoU < 0,5
- crise falhada: havia crise e disseste que não
- falso alarme: não havia crise e marcaste uma
- correto (sem crise): não havia e não marcaste

Os dados vêm da pasta `../chbmit/chb01` e as crises do `chb01-summary.txt`.
