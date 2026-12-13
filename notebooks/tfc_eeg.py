"""Funções comuns dos notebooks do TFC (CHB-MIT): ler os ficheiros .edf, filtrar, calcular métricas por intervalo
e guardar os resultados em CSV. Só precisa de numpy e pandas (não precisa de MNE nem de scipy).

Uso típico (a partir da pasta notebooks/):
    import tfc_eeg as tfc
    tfc.calcular_paciente("chb01")        # cria dados/base_chb01_20s.csv e dados/mi_sinal_chb01.csv
"""
import os
import random
import re
import time

import numpy as np
import pandas as pd

RAIZ = "../chbmit"            # pasta com os dados do CHB-MIT (chb01, chb02, ...)
DADOS = "dados"                # onde ficam os CSV de resultados
INTERVALO = 20                 # segundos de cada intervalo
N_SEM_CRISE = 7                # ficheiros sem crise a juntar aos que têm crise (por paciente)
SEMENTE = 0
FILTRO = (0.5, 30.0, 4)        # Butterworth passa-banda 0,5-30 Hz de 4.ª ordem, como na tese

# Os 21 canais distintos da montagem bipolar do CHB-MIT.
# (Nos ficheiros há 23: o T8-P8 aparece duas vezes e o P7-T7 é o T7-P7 com o sinal trocado.)
CANAIS = ["FP1-F7", "F7-T7", "T7-P7", "P7-O1", "FP1-F3", "F3-C3", "C3-P3", "P3-O1",
          "FP2-F4", "F4-C4", "C4-P4", "P4-O2", "FP2-F8", "F8-T8", "T8-P8", "P8-O2",
          "FZ-CZ", "CZ-PZ", "T7-FT9", "FT9-FT10", "FT10-T8"]

# Canais escolhidos pela tese (Tabela 2), por informação mútua e por paciente
TESE = {
    "chb01": ["F7-T7", "FT9-FT10", "F8-T8", "FP1-F7"],
    "chb02": ["F3-C3", "T8-P8", "P8-O2", "P7-O1", "C3-P3", "P3-O1"],
    "chb03": ["CZ-PZ", "P7-O1", "P3-O1", "F3-C3", "T7-P7", "T7-FT9"],
    "chb04": ["T8-P8", "P7-O1", "FT9-FT10", "T7-P7", "C4-P4", "FP1-F3"],
    "chb05": ["P8-O2", "C4-P4", "P4-O2", "CZ-PZ", "F4-C4", "T8-P8"],
    "chb06": ["FP2-F4", "FP2-F8", "FP1-F3", "C4-P4"],
    "chb07": ["P3-O1", "CZ-PZ", "FZ-CZ", "P7-O1", "F3-C3"],
    "chb08": ["FZ-CZ", "F4-C4", "C4-P4", "CZ-PZ"],
    "chb09": ["T8-P8", "P8-O2", "C3-P3", "F8-T8"],
    "chb10": ["T7-P7", "T7-FT9", "FT9-FT10", "P3-O1"],
    "chb11": ["P7-O1", "C3-P3", "P7-T7", "F7-T7", "F3-C3"],
    "chb12": ["F4-C4", "C4-P4", "F3-C3", "FZ-CZ", "FT9-FT10"],
    "chb13": ["FP1-F7", "F7-T7", "FP2-F8", "F3-C3"],
    "chb14": ["C3-P3", "C4-P4", "P3-O1", "FZ-CZ", "CZ-PZ"],
    "chb15": ["P7-T7", "P7-O1", "P3-O1", "PZ-OZ", "T7-FT9"],
    "chb16": ["C3-P3", "F3-C3", "F4-C4", "C4-P4"],
    "chb17": ["P4-O2", "P3-O1", "P8-O2", "T7-P7", "T8-P8"],
    "chb18": ["P8-O2", "FT9-FT10", "F8-T8", "F4-C4"],
    "chb19": ["C3-P3", "FT10-T8", "F3-C3", "T7-P7", "P4-O2", "T8-P8"],
    "chb20": ["T7-FT9", "FP2-F8", "C3-P3", "FT10-T8", "F7-T7", "FP1-F7"],
    "chb21": ["F7-T7", "FT9-FT10", "F8-T8", "FP1-F7"],
    "chb22": ["P7-O1", "T7-P7", "FZ-CZ", "P3-O1", "C3-P3", "F3-C3"],
    "chb23": ["P7-T7", "P7-O1", "F3-C3", "F7-T7"],
    "chb24": ["FZ-CZ", "F4-C4", "F3-C3", "F8-T8"],
}

BANDAS = {"delta": (0.5, 4), "teta": (4, 8), "alfa": (8, 13), "beta": (13, 30)}

# nome da coluna -> nome para os gráficos
METRICAS = {
    "variancia": "Variância", "amplitude_media": "Amplitude média", "pico_a_pico": "Pico a pico",
    "comprimento_curva": "Comprimento da curva", "energia_nao_linear": "Energia não linear",
    "assimetria": "Assimetria", "curtose": "Curtose",
    "cruzamentos_zero": "Cruzamentos por zero", "hjorth_mobilidade": "Mobilidade de Hjorth",
    "hjorth_complexidade": "Complexidade de Hjorth", "entropia_permutacao": "Entropia de permutação",
    "pot_delta": "Potência delta", "pot_teta": "Potência teta", "pot_alfa": "Potência alfa", "pot_beta": "Potência beta",
    "rel_delta": "Fração delta", "rel_teta": "Fração teta", "rel_alfa": "Fração alfa", "rel_beta": "Fração beta",
    "entropia_espectral": "Entropia espectral", "freq_limite_90": "Frequência-limite 90 %",
}
# métricas de "tamanho", que variam em várias ordens de grandeza: compara-se o logaritmo
EM_LOG = ["variancia", "amplitude_media", "pico_a_pico", "comprimento_curva", "energia_nao_linear",
          "pot_delta", "pot_teta", "pot_alfa", "pot_beta"]

PLANO = 0.01                  # variância (µV²) abaixo da qual um intervalo é considerado sem sinal

# Classes para a MI do sinal: valor de cada amostra em múltiplos do desvio típico do canal nesse ficheiro
LIMITES_SINAL = np.array([-8, -4, -2, -1, -0.5, 0, 0.5, 1, 2, 4, 8])


# ----------------------------------------------------------------------------- pacientes e crises
def listar_pacientes():
    """Pastas chbXX que têm o ficheiro -summary.txt e pelo menos um .edf."""
    out = []
    for p in sorted(os.listdir(RAIZ)):
        pasta = f"{RAIZ}/{p}"
        if re.fullmatch(r"chb\d\d", p) and os.path.exists(f"{pasta}/{p}-summary.txt") \
                and any(f.endswith(".edf") for f in os.listdir(pasta)):
            out.append(p)
    return out


def ler_crises(paciente):
    """Lê o summary e devolve {ficheiro: [(início, fim), ...]} em segundos."""
    txt = open(f"{RAIZ}/{paciente}/{paciente}-summary.txt", encoding="utf-8", errors="replace").read()
    crises = {}
    for bloco in txt.split("File Name:")[1:]:
        nome = bloco.split()[0]
        ini = re.findall(r"Seizure(?: \d+)? Start Time:\s*(\d+)", bloco)
        fim = re.findall(r"Seizure(?: \d+)? End Time:\s*(\d+)", bloco)
        crises[nome] = list(zip(map(int, ini), map(int, fim)))
    return crises


def escolher_ficheiros(paciente, crises=None):
    """Todos os ficheiros com crise + uma amostra de N_SEM_CRISE ficheiros sem crise que existam na pasta."""
    crises = crises or ler_crises(paciente)
    existe = lambda f: os.path.exists(f"{RAIZ}/{paciente}/{f}")
    com = [f for f, c in crises.items() if c and existe(f)]
    sem = [f for f, c in crises.items() if not c and existe(f)]
    random.Random(SEMENTE).shuffle(sem)
    return sorted(com) + sorted(sem[:N_SEM_CRISE])


def rotular(inicio, crises_do_ficheiro, intervalo=INTERVALO):
    """True nos intervalos em que mais de 50 % do tempo está dentro de uma crise."""
    dentro = np.zeros(len(inicio))
    for ini, fim in crises_do_ficheiro:
        dentro += np.clip(np.minimum(inicio + intervalo, fim) - np.maximum(inicio, ini), 0, None)
    return (dentro / intervalo) > 0.5


# ----------------------------------------------------------------------------- ler .edf e filtrar
def cabecalho_edf(caminho):
    """Lê o cabeçalho de um ficheiro EDF. Devolve um dicionário com os canais e o formato dos dados."""
    with open(caminho, "rb") as f:
        h = f.read(256)
        n_bytes_cab = int(h[184:192])
        n_reg = int(h[236:244])
        dur_reg = float(h[244:252])
        ns = int(h[252:256])
        campo = lambda tam: [f.read(tam).decode("latin-1").strip() for _ in range(ns)]
        nomes = campo(16); campo(80); campo(8)
        fis_min = np.array(campo(8), dtype=float); fis_max = np.array(campo(8), dtype=float)
        dig_min = np.array(campo(8), dtype=float); dig_max = np.array(campo(8), dtype=float)
        campo(80)
        n_amostras = np.array(campo(8), dtype=int)
    tam_reg = int(n_amostras.sum()) * 2
    tamanho = os.path.getsize(caminho)
    if n_reg < 0 or n_bytes_cab + n_reg * tam_reg > tamanho:           # ficheiro incompleto ou n.º de registos desconhecido
        n_reg = (tamanho - n_bytes_cab) // tam_reg
    with np.errstate(divide="ignore", invalid="ignore"):            # os canais vazios ("-") têm escala 0
        ganho = (fis_max - fis_min) / (dig_max - dig_min)
    return {"nomes": nomes, "n_reg": n_reg, "dur_reg": dur_reg, "n_amostras": n_amostras, "n_bytes_cab": n_bytes_cab,
            "ganho": ganho, "desvio": fis_min - dig_min * ganho,
            "completo": 0 < n_bytes_cab + int(h[236:244]) * tam_reg <= tamanho}


def ler_edf(caminho, canais=CANAIS):
    """Lê os canais pedidos de um .edf. Devolve (dados em microvolts com a forma (canais, amostras), frequência de amostragem),
    ou (None, None) se faltar algum canal. Quando um nome aparece duas vezes no ficheiro (T8-P8), usa-se o primeiro."""
    c = cabecalho_edf(caminho)
    indice = {}
    for i, nome in enumerate(c["nomes"]):
        indice.setdefault(nome.upper(), i)
    if any(k.upper() not in indice for k in canais):
        return None, None
    idx = [indice[k.upper()] for k in canais]
    n = c["n_amostras"]
    if len(set(n[idx])) != 1:
        return None, None
    fs = n[idx[0]] / c["dur_reg"]
    inicio = np.concatenate([[0], np.cumsum(n)])
    bruto = np.memmap(caminho, dtype="<i2", mode="r", offset=c["n_bytes_cab"], shape=(c["n_reg"], int(n.sum())))
    dados = np.empty((len(canais), c["n_reg"] * n[idx[0]]))
    for k, i in enumerate(idx):
        dados[k] = np.asarray(bruto[:, inicio[i]:inicio[i + 1]], dtype=float).ravel() * c["ganho"][i] + c["desvio"][i]
    del bruto
    return dados, float(fs)


def filtrar(dados, fs, banda=FILTRO):
    """Filtro Butterworth passa-banda sem atraso (equivalente a aplicar o filtro para a frente e para trás)."""
    lo, hi, ordem = banda
    n = dados.shape[-1]
    f = np.fft.rfftfreq(n, 1 / fs)
    with np.errstate(divide="ignore", invalid="ignore"):
        ganho = 1 / (1 + ((f ** 2 - lo * hi) / (f * (hi - lo))) ** (2 * ordem))
    ganho[0] = 0
    out = np.empty_like(dados)
    for i in range(dados.shape[0]):                       # canal a canal, para poupar memória
        out[i] = np.fft.irfft(np.fft.rfft(dados[i]) * ganho, n)
    return out


def ler_filtrado(paciente, ficheiro, canais=CANAIS):
    """Lê e filtra um ficheiro. Devolve (dados em microvolts, fs) ou (None, None) se faltarem canais."""
    dados, fs = ler_edf(f"{RAIZ}/{paciente}/{ficheiro}", canais)
    if dados is None:
        return None, None
    return filtrar(dados, fs), fs


# ----------------------------------------------------------------------------- métricas por intervalo
def _espectro(x, fs, seg_s=2):
    """Densidade espectral de potência pelo método de Welch (janelas de Hann de seg_s segundos, 50 % de sobreposição)."""
    n = int(seg_s * fs)
    passo = n // 2
    janela = np.hanning(n + 1)[:-1]
    k = (x.shape[-1] - n) // passo + 1
    P = 0
    for i in range(k):
        seg = x[..., i * passo:i * passo + n]
        seg = (seg - seg.mean(axis=-1, keepdims=True)) * janela
        P = P + np.abs(np.fft.rfft(seg, axis=-1)) ** 2
    P = P / (k * fs * (janela ** 2).sum())
    P[..., 1:-1] *= 2
    return np.fft.rfftfreq(n, 1 / fs), P


def calcular_metricas(x, fs):
    """x: (..., amostras) em microvolts. Devolve {nome: array com a forma de x sem o último eixo}."""
    x = x - x.mean(axis=-1, keepdims=True)
    d1 = np.diff(x, axis=-1)
    d2 = np.diff(d1, axis=-1)
    var, var1, var2 = x.var(axis=-1), d1.var(axis=-1), d2.var(axis=-1)
    var, var1 = np.maximum(var, 1e-20), np.maximum(var1, 1e-20)
    desvio = np.sqrt(var)
    mobilidade = np.sqrt(var1 / var)
    m = {
        "variancia": x.var(axis=-1, ddof=1),
        "amplitude_media": np.abs(x).mean(axis=-1),
        "pico_a_pico": np.ptp(x, axis=-1),
        "comprimento_curva": np.abs(d1).sum(axis=-1),
        "energia_nao_linear": np.abs(x[..., 1:-1] ** 2 - x[..., :-2] * x[..., 2:]).mean(axis=-1),
        "assimetria": (x ** 3).mean(axis=-1) / desvio ** 3,
        "curtose": (x ** 4).mean(axis=-1) / desvio ** 4 - 3,
        "cruzamentos_zero": (np.signbit(x[..., 1:]) != np.signbit(x[..., :-1])).sum(axis=-1) / (x.shape[-1] / fs),  # por segundo
        "hjorth_mobilidade": mobilidade,
        "hjorth_complexidade": np.sqrt(var2 / var1) / mobilidade,
    }
    # entropia de permutação (ordem 3): frequência dos 6 padrões de subida/descida em 3 amostras seguidas
    a, b, c = x[..., :-2], x[..., 1:-1], x[..., 2:]
    padrao = (a < b).astype(np.int8) + 2 * (b < c) + 4 * (a < c)
    freq = np.stack([(padrao == k).mean(axis=-1) for k in range(8)], axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        m["entropia_permutacao"] = -np.where(freq > 0, freq * np.log2(freq), 0).sum(axis=-1) / np.log2(6)
    # espectro
    f, P = _espectro(x, fs)
    util = (f >= 0.5) & (f <= 30)
    f, P = f[util], P[..., util]
    total = np.maximum(P.sum(axis=-1), 1e-30)
    for nome, (lo, hi) in BANDAS.items():
        banda = P[..., (f >= lo) & (f < hi)].sum(axis=-1) * (f[1] - f[0])
        m[f"pot_{nome}"] = banda
        m[f"rel_{nome}"] = banda / (total * (f[1] - f[0]))
    pn = P / total[..., None]
    with np.errstate(divide="ignore", invalid="ignore"):
        m["entropia_espectral"] = -np.where(pn > 0, pn * np.log2(pn), 0).sum(axis=-1) / np.log2(len(f))
    m["freq_limite_90"] = f[np.argmax(np.cumsum(pn, axis=-1) >= 0.90, axis=-1)]
    return m


def processar_ficheiro(paciente, ficheiro, crises_do_ficheiro, canais=CANAIS, intervalo=INTERVALO):
    """Devolve duas tabelas, ou (None, None) se faltarem canais:
    (1) uma linha por (intervalo, canal) com as métricas;
    (2) contagens de amostras do sinal por classe de valor, em crise e fora dela (para a MI do sinal)."""
    dados, fs = ler_filtrado(paciente, ficheiro, canais)
    if dados is None:
        return None, None
    n = int(intervalo * fs)
    n_int = dados.shape[1] // n
    inicio = np.arange(n_int) * intervalo
    crise = rotular(inicio, crises_do_ficheiro, intervalo)
    partes = {}
    for a in range(0, n_int, 60):                         # em blocos de 60 intervalos, para poupar memória
        b = min(a + 60, n_int)
        for k, v in calcular_metricas(dados[:, a * n:b * n].reshape(len(canais), b - a, n), fs).items():
            partes.setdefault(k, []).append(v)
    t = pd.DataFrame({"paciente": paciente, "ficheiro": ficheiro, "canal": np.repeat(canais, n_int),
                      "t_ini": np.tile(inicio, len(canais)), "crise": np.tile(crise, len(canais))})
    for k, v in partes.items():
        t[k] = np.concatenate(v, axis=1).ravel()

    tempo = np.arange(dados.shape[1]) / fs
    em_crise = np.zeros(dados.shape[1], dtype=bool)
    for ini, fim in crises_do_ficheiro:
        em_crise |= (tempo >= ini) & (tempo < fim)
    n_classes = len(LIMITES_SINAL) + 1
    linhas = []
    for i, c in enumerate(canais):
        centro = np.median(dados[i])
        escala = np.median(np.abs(dados[i] - centro)) + 1e-12
        classe = np.digitize((dados[i] - centro) / escala, LIMITES_SINAL)
        linhas.append(pd.DataFrame({"paciente": paciente, "ficheiro": ficheiro, "canal": c, "classe": np.arange(n_classes),
                                    "n_normal": np.bincount(classe[~em_crise], minlength=n_classes),
                                    "n_crise": np.bincount(classe[em_crise], minlength=n_classes)}))
    return t, pd.concat(linhas, ignore_index=True)


# ----------------------------------------------------------------------------- calcular e guardar
def caminhos(paciente, intervalo=INTERVALO):
    return f"{DADOS}/base_{paciente}_{intervalo}s.csv", f"{DADOS}/mi_sinal_{paciente}.csv"


def calcular_paciente(paciente, tempo_max=None, verbose=True):
    """Calcula (ou continua a calcular) as métricas de um paciente e guarda-as em dados/.
    Pode ser interrompido e retomado: os ficheiros já processados não são repetidos.
    Devolve True quando o paciente está completo."""
    os.makedirs(DADOS, exist_ok=True)
    t0 = time.time()
    csv, csv_sinal = caminhos(paciente)
    feitos_txt = f"{DADOS}/base_{paciente}_{INTERVALO}s.feitos.txt"
    feitos = open(feitos_txt).read().split() if os.path.exists(feitos_txt) else []
    crises = ler_crises(paciente)
    completo = True
    for f in escolher_ficheiros(paciente, crises):
        if f in feitos:
            continue
        if tempo_max and time.time() - t0 > tempo_max:
            return False
        caminho = f"{RAIZ}/{paciente}/{f}"
        if time.time() - os.path.getmtime(caminho) < 120 or not cabecalho_edf(caminho)["completo"]:
            if verbose:
                print(f"{paciente}: {f} ainda está a ser copiado ou está incompleto; fica para depois")
            completo = False
            continue
        t, h = processar_ficheiro(paciente, f, crises[f])
        if t is None:
            if verbose:
                print(f"{paciente}: {f} não tem os 21 canais habituais; ignorado")
        else:
            t.to_csv(csv, mode="a", index=False, header=not os.path.exists(csv), float_format="%.6g")
            h.to_csv(csv_sinal, mode="a", index=False, header=not os.path.exists(csv_sinal))
            if verbose:
                print(f"{paciente}: {f} feito ({time.time() - t0:.0f} s)")
        with open(feitos_txt, "a") as fh:
            fh.write(f + "\n")
    return completo


def pacientes_com_dados(intervalo=INTERVALO):
    """Pacientes que já têm as métricas calculadas em dados/."""
    if not os.path.isdir(DADOS):
        return []
    return sorted(f[5:10] for f in os.listdir(DADOS) if re.fullmatch(rf"base_chb\d\d_{intervalo}s\.csv", f))


def carregar(pacientes=None):
    """Lê as tabelas guardadas. Devolve (métricas por intervalo e canal, contagens para a MI do sinal)."""
    pacientes = pacientes or pacientes_com_dados()
    m = pd.concat([pd.read_csv(caminhos(p)[0]) for p in pacientes], ignore_index=True)
    # Retirar intervalos com o sinal plano (sem registo: zeros no ficheiro). Acontece no fim do chb17b_69.
    plano = m.groupby(["paciente", "ficheiro", "t_ini"]).variancia.transform("median") < PLANO
    m = m[~plano].reset_index(drop=True)
    h = pd.concat([pd.read_csv(caminhos(p)[1]) for p in pacientes], ignore_index=True)
    h = h.groupby(["paciente", "canal", "classe"], as_index=False)[["n_normal", "n_crise"]].sum()
    return m, h


# ----------------------------------------------------------------------------- medidas de separação
def mi_contagens(conj):
    """Informação mútua (bits) a partir de uma tabela de contagens (classes x 2)."""
    p = np.asarray(conj, dtype=float)
    p = p / p.sum()
    esperado = p.sum(axis=1, keepdims=True) @ p.sum(axis=0, keepdims=True)
    ok = p > 0
    return float((p[ok] * np.log2(p[ok] / esperado[ok])).sum())


def informacao_mutua(valores, rotulo, caixas=10):
    """Informação mútua (bits) entre uma métrica (dividida em `caixas` classes de igual tamanho) e um rótulo sim/não."""
    limites = np.quantile(valores, np.linspace(0, 1, caixas + 1)[1:-1])
    conj = np.zeros((caixas, 2))
    np.add.at(conj, (np.digitize(valores, limites), np.asarray(rotulo).astype(int)), 1)
    return mi_contagens(conj)


def auc(a, b):
    """Probabilidade de um valor de `a` ser maior do que um de `b` (0,5 = sem separação, 1 = separa sempre)."""
    todos = pd.Series(np.concatenate([a, b])).rank().to_numpy()
    n1, n0 = len(a), len(b)
    return (todos[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def canais_por_mi(h, k=6):
    """Para cada paciente, os k canais com maior MI entre o sinal e crise/não crise. Devolve (escolhidos, tabela de MI)."""
    mi = {p: g.groupby("canal")[["n_normal", "n_crise"]].apply(lambda x: mi_contagens(x.to_numpy()))
          for p, g in h.groupby("paciente")}
    mi = pd.DataFrame(mi).reindex(CANAIS)
    return {p: list(mi[p].sort_values(ascending=False).index[:k]) for p in mi.columns}, mi


def normalizar(m, colunas=None):
    """Põe cada métrica em relação ao seu ficheiro e canal: (valor - mediana) / dispersão típica.
    As métricas de "tamanho" são comparadas em logaritmo."""
    colunas = colunas or list(METRICAS)
    z = m[["paciente", "ficheiro", "canal", "t_ini", "crise"]].copy()
    chave = [m.paciente, m.ficheiro, m.canal]
    for col in colunas:
        v = np.log10(m[col].clip(lower=1e-12)) if col in EM_LOG else m[col]
        mediana = v.groupby(chave).transform("median")
        dispersao = (v - mediana).abs().groupby(chave).transform("median") * 1.4826
        # Piso para a dispersão: num ficheiro em que a métrica quase não varia (por exemplo valores repetidos),
        # a dispersão seria ~0 e qualquer diferença daria um valor enorme. Usa-se no mínimo 10 % da dispersão típica
        # desse canal no paciente (e 10 % da dispersão típica da métrica em geral).
        piso = dispersao.groupby([m.paciente, m.canal]).transform("median") * 0.1
        piso = np.maximum(piso, dispersao.median() * 0.1) + 1e-12
        z[col] = (v - mediana) / np.maximum(dispersao, piso)
    return z


def por_intervalo(z, escolhidos, colunas=None):
    """Média dos canais escolhidos de cada paciente: uma linha por intervalo."""
    colunas = colunas or list(METRICAS)
    usar = pd.concat([z[(z.paciente == p) & z.canal.isin(c)] for p, c in escolhidos.items()])
    return usar.groupby(["paciente", "ficheiro", "t_ini"], as_index=False).agg({"crise": "first", **{c: "mean" for c in colunas}})


def avaliar(d, positivo, negativo, colunas=None, min_positivos=3):
    """Para cada paciente e métrica compara os intervalos `positivo` (por exemplo crise) com os `negativo` (normal).
    Devolve uma tabela com: AUC, sentido (sobe/desce), separação = max(AUC, 1-AUC),
    falsos alarmes (% de negativos do lado dos positivos quando se apanham 90 % dos positivos) e MI (bits)."""
    colunas = colunas or list(METRICAS)
    linhas = []
    for p, g in d.groupby("paciente"):
        pos, neg = g[positivo.loc[g.index]], g[negativo.loc[g.index]]
        if len(pos) < min_positivos or len(neg) < min_positivos:
            continue
        rot = np.r_[np.ones(len(pos), bool), np.zeros(len(neg), bool)]
        for col in colunas:
            a, b = pos[col].to_numpy(), neg[col].to_numpy()
            A = auc(a, b)
            sobe = A >= 0.5
            fa = (b > np.quantile(a, 0.10)).mean() if sobe else (b < np.quantile(a, 0.90)).mean()
            linhas.append({"paciente": p, "col": col, "metrica": METRICAS[col], "AUC": A, "sentido": "sobe" if sobe else "desce",
                           "separacao": max(A, 1 - A), "falsos_alarmes_%": 100 * fa,
                           "MI": informacao_mutua(np.r_[a, b], rot)})
    return pd.DataFrame(linhas)


def calcular_tudo(verbose=True):
    """Calcula as métricas de todos os pacientes que têm ficheiros .edf na pasta TFC (só o que ainda falta)."""
    for p in listar_pacientes():
        completo = calcular_paciente(p, verbose=verbose)
        if verbose and not completo:
            print(f"{p}: ficou por acabar (há ficheiros incompletos)")


# ----------------------------------------------------------------------------- gráfico dos sinais
def primeira_crise(paciente):
    """Primeiro ficheiro com crise que existe na pasta do paciente (ou None)."""
    for f, c in ler_crises(paciente).items():
        if c and os.path.exists(f"{RAIZ}/{paciente}/{f}"):
            return f
    return None


def desenhar_sinais(paciente, ficheiro, canais, k_crise=0, tabela=None, metricas=None, antes_s=120, depois_s=120, guardar=None):
    """Sinais por intervalo de tempo à volta de uma crise, com as informações do estudo no título.
    Em cima: o sinal filtrado de cada canal, com os intervalos marcados e a crise sombreada.
    Em baixo: a variância de cada canal por intervalo ou, se forem dadas `tabela` (uma linha por intervalo) e `metricas`,
    o valor dessas métricas por intervalo."""
    import matplotlib.pyplot as plt
    crises = ler_crises(paciente)[ficheiro]
    ini, fim = crises[k_crise]
    dados, fs = ler_filtrado(paciente, ficheiro, canais)
    t0 = max(0, (ini - antes_s) // INTERVALO * INTERVALO)            # começa numa fronteira de intervalo
    t1 = min(dados.shape[1] / fs, fim + depois_s)
    dados = dados[:, int(t0 * fs):int(t1 * fs)]
    t = t0 + np.arange(dados.shape[1]) / fs
    paineis = metricas if (tabela is not None and metricas) else ["variancia"]
    fig, eixos = plt.subplots(1 + len(paineis), 1, figsize=(14, 7 + 2.1 * len(paineis)), sharex=True,
                              gridspec_kw={"height_ratios": [3.2] + [1.2 if len(paineis) == 1 else 1] * len(paineis)})
    ax = eixos[0]
    passo = 6 * dados.std()
    for i, y in enumerate(dados):
        ax.plot(t, y - y.mean() + (len(canais) - 1 - i) * passo, lw=0.5, color="k")
    ax.set_yticks([(len(canais) - 1 - i) * passo for i in range(len(canais))])
    ax.set_yticklabels(canais)
    bordas = np.arange(t0, t1 + 1, INTERVALO)
    for a in eixos:
        a.axvspan(ini, fim, color="red", alpha=0.15)
        for b in bordas:
            a.axvline(b, color="gray", lw=0.4, ls=":")
    if paineis == ["variancia"]:
        n = int(INTERVALO * fs)
        k = dados.shape[1] // n
        var = dados[:, :k * n].reshape(len(canais), k, n).var(axis=2, ddof=1)
        for i, c in enumerate(canais):
            eixos[1].plot(t0 + (np.arange(k) + 0.5) * INTERVALO, var[i], marker="o", ms=3, lw=1, label=c)
        eixos[1].set_yscale("log")
        eixos[1].set_ylabel("variância do intervalo (µV²)")
        eixos[1].legend(ncol=len(canais), fontsize=8, loc="upper left")
        eixos[-1].set_xlabel("tempo no ficheiro (s)")
    else:
        d = tabela[(tabela.paciente == paciente) & (tabela.ficheiro == ficheiro) & (tabela.t_ini >= t0) & (tabela.t_ini + INTERVALO <= t1)]
        for a, col in zip(eixos[1:], metricas):
            a.plot(d.t_ini + INTERVALO / 2, d[col], marker="o", ms=4, lw=1.2, color="tab:blue")
            a.scatter(d.t_ini[d.crise] + INTERVALO / 2, d.loc[d.crise, col], color="tab:red", s=40, zorder=3)
            a.axhline(0, color="gray", lw=0.6, ls=":")
            a.set_ylabel(METRICAS[col], fontsize=9)
            a.grid(axis="y", alpha=0.3)
        eixos[-1].set_xlabel("tempo no ficheiro (s) · métricas em desvios em relação ao valor habitual do ficheiro; "
                             "ponto vermelho = intervalo que conta como crise")
    n_crise = int(rotular(np.array(bordas[:-1]), crises).sum())
    ax.set_title(f"{paciente} · {ficheiro} · crise {k_crise + 1} de {len(crises)}: início {ini} s, fim {fim} s "
                 f"(duração {fim - ini} s) · intervalos de {INTERVALO} s que contam como crise: {n_crise}\n"
                 f"canais escolhidos pela MI do sinal: {', '.join(canais)}", fontsize=11)
    fig.tight_layout()
    if guardar:
        fig.savefig(guardar, dpi=110)
    plt.show()
