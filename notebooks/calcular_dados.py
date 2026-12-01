"""Calcula as métricas de todos os pacientes que estão na pasta TFC e guarda-as em notebooks/dados/.
Correr a partir da pasta notebooks/:   python calcular_dados.py
Pode ser interrompido e retomado: o que já está feito não é repetido."""
import sys
import time

import tfc_eeg as tfc

tempo_max = float(sys.argv[1]) if len(sys.argv) > 1 else None
t0 = time.time()
for p in tfc.listar_pacientes():
    resto = None if tempo_max is None else tempo_max - (time.time() - t0)
    if resto is not None and resto <= 0:
        break
    completo = tfc.calcular_paciente(p, tempo_max=resto)
    print(f"== {p}: {'completo' if completo else 'por acabar'}", flush=True)
