import re
import json
import html
import io
import os
import threading
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.ticker import FormatStrFormatter, MaxNLocator

st.set_page_config(
    page_title="Gerador RSM — Superfície de Resposta",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================================
# TEMA (CSS) — 100% offline: sem Google Fonts, sem CDN.
# Fontes: o corpo usa a fonte já embutida no Streamlit; os títulos usam Georgia
# (presente no Windows e no macOS). Paleta: verde-petróleo sobre fundo frio claro.
# =========================================================================
st.markdown(
    """
    <style>
    :root {
        --paper: #FFFFFF;
        --panel: #FFFFFF;
        --side: #F2F2F2;
        --line: #D4D4D4;          /* divisórias */
        --field-line: #8A8A8A;    /* bordas de campos (3,4:1 sobre branco) */
        --ink: #111111;           /* texto principal (18,9:1 sobre branco) */
        --muted: #4A4A4A;         /* texto secundário (8,9:1 sobre branco, 7,9:1 sobre o menu lateral) */
        --accent: #262626;        /* botões e destaques (15:1 com texto branco) */
        --soft: #E8E8E8;          /* fundo de seleção e de passar o mouse */
        --serif: Georgia, "Times New Roman", serif;
        --mono: "Source Code Pro", ui-monospace, Consolas, Menlo, monospace;
    }
    html { color-scheme: light; }

    /* ---------- Base: sempre tema claro, texto preto ---------- */
    .stApp { background: var(--paper); color: var(--ink) !important; }
    [data-testid="stHeader"] { background: transparent; }
    #MainMenu, footer, [data-testid="stMainMenu"], [data-testid="stAppDeployButton"], .stDeployButton {
        display: none !important;
    }
    .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1240px; }
    .stApp a { color: var(--ink); text-decoration: underline; }

    .stApp h1, .stApp h2, .stApp h3 {
        font-family: var(--serif);
        color: var(--ink) !important;
        letter-spacing: -0.01em;
    }
    .stApp h2 {
        font-size: 1.5rem; font-weight: 400; margin-top: 1.8rem;
        padding-bottom: .35rem; border-bottom: 1px solid var(--line);
    }
    .stApp h3 { font-size: 1.2rem; font-weight: 700; }
    .stApp [data-testid="stMarkdownContainer"] p,
    .stApp [data-testid="stMarkdownContainer"] li,
    .stApp [data-testid="stWidgetLabel"] p,
    .stApp label { color: var(--ink); }
    .stApp [data-testid="stCaptionContainer"],
    .stApp [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }

    /* ---------- Cabeçalho ---------- */
    .stApp .rsm-head { display: flex; align-items: center; gap: 1rem; margin-bottom: 0; }
    .stApp .rsm-head svg { flex: none; }
    .stApp .rsm-head h1.rsm-title {
        font-size: 2.1rem; font-weight: 400; line-height: 1.1; letter-spacing: -0.015em;
        margin: 0; padding: 0;
    }
    .stApp .rsm-lead { color: var(--muted) !important; font-size: .95rem; max-width: 62ch; margin: .25rem 0 0; }
    .stApp .rsm-lead code {
        background: var(--soft); padding: 1px 6px; border-radius: 4px;
        color: var(--ink); font-weight: 600;
    }
    @media (max-width: 640px) {
        .stApp .rsm-head h1.rsm-title { font-size: 1.9rem; }
        .stApp .rsm-head svg { width: 44px; height: 44px; }
    }

    /* ---------- Menu lateral ---------- */
    [data-testid="stSidebar"] { background: var(--side) !important; border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] label p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: var(--ink) !important; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }
    [data-testid="stSidebar"] [data-testid="stRadioButton"] label p,
    [data-testid="stSidebar"] [data-testid="stCheckbox"] label p { font-weight: 500; }

    /* Abas do menu lateral: Equação / Dados / Gráfico */
    [data-baseweb="tab-list"] { gap: .25rem; }
    [data-baseweb="tab"] { padding: .5rem .9rem; }
    [data-testid="stSidebar"] [data-baseweb="tab"] p { color: var(--muted) !important; font-weight: 600; }
    [data-testid="stSidebar"] [data-baseweb="tab"][aria-selected="true"] p { color: var(--ink) !important; }
    [data-baseweb="tab-highlight"] { background-color: var(--accent) !important; height: 3px; }
    [data-baseweb="tab-border"] { background-color: var(--line) !important; }

    /* Título de seção dentro das abas */
    .stApp .sec-title {
        font-weight: 700; font-size: .95rem; color: var(--ink);
        margin: 1.1rem 0 .4rem; padding-top: .8rem; border-top: 1px solid var(--line);
    }

    /* ---------- Painéis recolhíveis ---------- */
    [data-testid="stExpander"], .stExpander {
        background: var(--panel) !important;
        border: 1px solid var(--line) !important;
        border-radius: 10px !important;
    }
    [data-testid="stExpander"] summary, .stExpander summary { font-weight: 600; }

    /* ---------- Campos ---------- */
    [data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
        background: #FFFFFF !important;
        border-color: var(--field-line) !important;
        border-radius: 8px !important;
    }
    [data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within,
    [data-baseweb="select"] > div:focus-within {
        border-color: var(--ink) !important;
        box-shadow: 0 0 0 3px rgba(17, 17, 17, .18);
    }
    input::placeholder, textarea::placeholder { color: #5C5C5C !important; opacity: 1 !important; }
    [data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea,
    [data-baseweb="select"] div, [data-baseweb="select"] span, [data-baseweb="select"] input {
        color: var(--ink) !important;
    }
    [data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea { background: #FFFFFF !important; }
    [data-baseweb="select"] svg { fill: var(--ink) !important; }
    .st-key-formula_input textarea, .st-key-formula_input input {
        font-family: var(--mono) !important;
        font-size: 1rem !important;
        padding: .7rem .9rem !important;
    }

    /* Sliders */
    [data-baseweb="slider"] [role="slider"] { background-color: var(--accent) !important; }
    [data-testid="stSliderThumbValue"], [data-testid="stSliderThumbValue"] * {
        color: var(--ink) !important; font-weight: 700;
    }
    [data-testid="stTickBarMin"], [data-testid="stTickBarMax"] { color: var(--muted) !important; }

    /* Etiquetas de seleção múltipla: texto preto sobre cinza claro */
    [data-baseweb="tag"] { background-color: #E0E0E0 !important; border: 1px solid #9A9A9A; }
    [data-baseweb="tag"], [data-baseweb="tag"] span, [data-baseweb="tag"] p { color: var(--ink) !important; }
    [data-baseweb="tag"] svg { fill: var(--ink) !important; }

    [data-testid="stFileUploaderDropzone"] {
        background: var(--panel); border: 1.5px dashed var(--field-line); border-radius: 10px;
    }

    /* ---------- Listas suspensas, dicas e popovers: sempre claros ---------- */
    [data-baseweb="popover"] > div, [data-baseweb="menu"], [data-testid="stPopoverBody"] {
        background: #FFFFFF !important;
    }
    [data-baseweb="menu"] li, [data-baseweb="menu"] li *,
    [data-testid="stPopoverBody"] p, [data-testid="stPopoverBody"] label,
    [data-testid="stPopoverBody"] span { color: var(--ink) !important; }
    [data-baseweb="menu"] li:hover, [data-baseweb="menu"] li[aria-selected="true"] {
        background: var(--soft) !important;
    }
    [data-testid="stTooltipContent"] {
        background: #FFFFFF !important; border: 1px solid var(--field-line);
    }
    [data-testid="stTooltipContent"], [data-testid="stTooltipContent"] * { color: var(--ink) !important; }

    /* ---------- Botões ---------- */
    .stButton > button, .stDownloadButton > button {
        border-radius: 8px; border: 1px solid var(--field-line);
        background: var(--panel); color: var(--ink); font-weight: 500;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color: var(--ink); background: var(--soft);
    }
    .stButton > button:focus-visible, .stDownloadButton > button:focus-visible {
        outline: 2px solid var(--ink); outline-offset: 2px;
    }

    /* ---------- Cartões e métricas ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--line); border-radius: 12px; }
    [data-testid="stMetric"] {
        background: var(--panel); border: 1px solid var(--line);
        border-radius: 10px; padding: .7rem 1rem;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { color: var(--muted) !important; }
    [data-testid="stMetricValue"] { font-family: var(--serif); }
    [data-testid="stAlert"] { border-radius: 10px; }

    .model-card {
        background: var(--panel);
        border: 1px solid var(--line);
        border-left: 4px solid var(--accent);
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.1rem;
    }
    .model-card .eq {
        font-family: var(--mono);
        font-size: .95rem;
        font-weight: 600;
        overflow-x: auto;
        white-space: nowrap;
        padding-bottom: .4rem;
        color: var(--ink);
    }
    .model-card .conds { display: flex; flex-wrap: wrap; gap: .4rem; margin-top: .6rem; }
    .model-card .cond {
        border: 1px solid #B5B5B5;
        border-radius: 999px;
        padding: 2px 11px;
        font-size: .85rem;
        color: var(--ink);
        background: var(--soft);
        font-weight: 500;
    }
    .model-card .cond b { color: var(--ink); margin-right: .3rem; font-weight: 700; }
    .model-card .none { color: var(--muted); font-size: .9rem; }

    /* ---------- Seletor do tipo de gráfico (controle segmentado) ---------- */
    .st-key-graph_view [role="radiogroup"] {
        display: inline-flex; flex-wrap: wrap; gap: .3rem;
        background: var(--side); border: 1px solid var(--line);
        border-radius: 12px; padding: .3rem;
    }
    .st-key-graph_view label {
        margin: 0; padding: .45rem 1.05rem; border-radius: 9px; cursor: pointer;
        transition: background .15s ease;
    }
    .st-key-graph_view label:hover { background: rgba(255, 255, 255, .7); }
    .st-key-graph_view label > div:not(:has([data-testid="stMarkdownContainer"])) {
        position: absolute; opacity: 0; width: 0; height: 0; overflow: hidden;
    }
    .st-key-graph_view label p { margin: 0; font-weight: 500; }
    .st-key-graph_view label:has(input:checked) {
        background: var(--accent); box-shadow: 0 1px 3px rgba(0, 0, 0, .25);
    }
    .st-key-graph_view label:has(input:checked) p { color: #FFFFFF !important; font-weight: 700; }
    .st-key-graph_view label:has(input:focus-visible) { outline: 2px solid var(--ink); outline-offset: 2px; }
    @media (min-width: 900px) { .st-key-graph_view { display: flex; justify-content: flex-end; } }

    /* ---------- Gráfico: ocupa a tela sem precisar rolar ---------- */
    .st-key-area_grafico h2 { margin-top: .2rem; font-size: 1.3rem; }
    .st-key-area_grafico img {
        display: block; margin: 0 auto; width: auto !important; max-width: 100%;
        height: auto; max-height: 74vh; object-fit: contain;
    }
    .st-key-area_grafico iframe { height: clamp(520px, 76vh, 820px) !important; }

    /* ---------- Botão Encerrar programa (vermelho) ---------- */
    .st-key-btn_encerrar button {
    background: #E03322 !important;
    color: #B02323 !important;
    border: 1px solid #7A0016 !important;
    font-weight: 700 !important;
    }
    .st-key-btn_encerrar button:hover {
    background: #E03322 !important;
    border-color: #5C0010 !important;
    color: #B02323 !important;
    }
    .st-key-btn_encerrar button:focus-visible {
    outline: 2px solid #B00020;
    outline-offset: 2px;
     }

    /* ---------- Créditos ---------- */
    .stApp .rsm-credit {
        border-top: 1px solid var(--line); margin-top: 2rem; padding-top: .9rem;
        text-align: center; font-size: .85rem; color: var(--muted);
    }
    .stApp .rsm-credit b { color: var(--ink); }
    </style>
    """,
    unsafe_allow_html=True,
)

# Símbolo: curvas de nível (elipses) + um ponto experimental. Desenhado em SVG, sem imagens externas.
CREDITO_CURTO = "Gerador RSM · Francisquini & Oliveira"
CITACAO = (
    "FRANCISQUINI, Carlos E.; OLIVEIRA, Paulo R. de.. Gerador RSM: visualização de superfícies de resposta [software]. 2026. "
    "Zenodo. https://doi.org/10.5281/zenodo.24685973. Desenvolvido com o auxílio do Claude (Anthropic)."
)

LOGO_SVG = (
    '<svg viewBox="0 0 56 56" width="48" height="48" role="img" aria-label="Curvas de nível de uma superfície de resposta">'
    '<rect width="56" height="56" rx="14" fill="#262626"/>'
    '<g fill="none" stroke="#E0E0E0" stroke-width="2" transform="rotate(-28 28 28)">'
    '<ellipse cx="28" cy="28" rx="21" ry="12"/><ellipse cx="28" cy="28" rx="14" ry="7.5"/>'
    '<ellipse cx="28" cy="28" rx="7" ry="3.5"/></g>'
    '<circle cx="40" cy="19" r="3.4" fill="#FFFFFF" stroke="#262626" stroke-width="1.4"/></svg>'
)

_c_titulo, seletor_grafico = st.columns([5, 4], vertical_alignment="center")
_c_titulo.markdown(
    f'<div class="rsm-head">{LOGO_SVG}<div><h1 class="rsm-title">Superfície de Resposta</h1>'
    '<p class="rsm-lead">Escreva a equação na aba <b>Equação</b> do menu lateral. Cada letra além de <code>X</code> '
    "e <code>Y</code> vira um controle deslizante automaticamente.</p></div></div>",
    unsafe_allow_html=True,
)
area_grafico = st.container(key="area_grafico")  # o gráfico fica logo abaixo do título
area_modelo = st.container()                     # equação, pontos e métricas ficam abaixo do gráfico
area_rodape = st.container()                     # créditos
area_rodape.markdown(
    '<div class="rsm-credit"><b>Gerador RSM</b> · criado por <b>Francisquini</b> & <b>Oliveira</b> · '
    "desenvolvido com o auxílio do <b>Claude</b>, IA da <b>Anthropic</b></div>",
    unsafe_allow_html=True,
)
with area_rodape.expander("Como citar este programa"):
    st.markdown("Se o Gerador RSM ajudou no seu trabalho, por favor cite:")
    st.code(CITACAO, language=None)
    st.markdown(
        "Autores: \n\n"
        "**Francisquini, Carlos Eduardo** · [ORCID](https://orcid.org/0009-0009-4316-5036) · [Currículo Lattes](https://busca-cv-lattes.cnpq.br/curriculo/8499246408465393) \n\n"
        "**Oliveira, Paulo Roberto de** · [ORCID](https://orcid.org/0000-0001-8355-3716) · [Currículo Lattes]( https://busca-cv-lattes.cnpq.br/curriculo/9575861118583449)"
    )

# =========================================================================
# UTILITÁRIOS PARA A FÓRMULA LIVRE (ESTILO DESMOS)
# =========================================================================
RESERVED_NAMES = {
    "X", "Y", "x", "y", "np", "abs", "exp", "sqrt", "sin", "cos", "tan",
    "log", "log10", "pi", "e", "pow", "min", "max",
}

# identificador que NÃO faz parte de número (1e-3) nem de atributo (np.exp)
_RE_IDENT = re.compile(r"(?<![\w.])[A-Za-z_]\w*")
# "nome(arg1, arg2) = expr"  ou  "nome = expr"  (ignora ==, <=, >=)
_RE_DEF = re.compile(r"^\s*([A-Za-z_]\w*)\s*(?:\(\s*([^()]*?)\s*\))?\s*=(?!=)\s*(.+?)\s*$")


def parse_formula(texto: str) -> dict:
    """Interpreta um bloco de definições, uma por linha (ou separadas por ';').

        L(x,y) = c0 + c1*x + c2*y + c3*x*y     <- função auxiliar
        f(x,y) = e^L(x,y)/(1 - e^L(x,y))       <- função de função

    Saída (Z): a linha chamada Z, ou, se não houver, a ÚLTIMA linha.
    Se a saída for uma função de 2 argumentos, ela é chamada com (X, Y).
    Letras que não são X, Y, funções ou nomes definidos viram sliders.
    """
    itens = []
    for bruta in texto.replace(";", "\n").splitlines():
        linha = bruta.split("#", 1)[0].strip()
        if not linha:
            continue
        m = _RE_DEF.match(linha)
        if not m:
            itens.append({"tipo": "expr", "nome": None, "args": [], "expr": linha})
            continue
        nome, args, expr = m.groups()
        if args is None:
            itens.append({"tipo": "valor", "nome": nome, "args": [], "expr": expr})
        else:
            lista = [a.strip() for a in args.split(",") if a.strip()]
            for a in lista:
                if not re.fullmatch(r"[A-Za-z_]\w*", a):
                    raise ValueError(f"argumento inválido '{a}' em '{linha}'.")
            itens.append({"tipo": "func", "nome": nome, "args": lista, "expr": expr})

    if not itens:
        raise ValueError("escreva uma fórmula.")

    saida = next((it for it in itens if it["nome"] == "Z"), itens[-1])
    if saida["tipo"] == "func":
        if len(saida["args"]) not in (0, 2):
            raise ValueError(
                f"a função de saída '{saida['nome']}' deve ter 2 argumentos (x, y), "
                f"mas tem {len(saida['args'])}."
            )
        chamada = f"{saida['nome']}(X, Y)" if saida["args"] else f"{saida['nome']}()"
    elif saida["tipo"] == "valor":
        chamada = saida["nome"]
    else:
        chamada = saida["expr"]

    definidos = {it["nome"] for it in itens if it["nome"]}
    excluidos = RESERVED_NAMES | definidos
    variaveis, vistas = [], set()
    for it in itens:
        locais = set(it["args"])
        for t in _RE_IDENT.findall(it["expr"]):
            if t in excluidos or t in locais or t in vistas:
                continue
            vistas.add(t)
            variaveis.append(t)

    return {"itens": itens, "chamada": chamada, "variaveis": variaveis}


def avaliar_formula(parsed: dict, X, Y, s_vals: dict):
    ns = {
        "__builtins__": None,
        "X": X, "Y": Y, "x": X, "y": Y,
        "np": np, "abs": np.abs, "exp": np.exp, "sqrt": np.sqrt,
        "sin": np.sin, "cos": np.cos, "tan": np.tan, "log": np.log, "log10": np.log10,
        "pi": np.pi, "e": np.e, "pow": np.power, "min": np.minimum, "max": np.maximum,
    }
    ns.update(s_vals)
    for it in parsed["itens"]:
        if it["tipo"] == "func":
            # ns serve de "globals": funções definidas antes/depois enxergam umas às outras
            ns[it["nome"]] = eval(f"lambda {', '.join(it['args'])}: ({it['expr']})", ns)
        elif it["tipo"] == "valor":
            ns[it["nome"]] = eval(it["expr"], ns)
    return eval(parsed["chamada"], ns)


def _fim_grupo(s: str, i: int) -> int:
    """s[i] == '('. Devolve o índice logo após o ')' correspondente."""
    prof = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            prof += 1
        elif s[j] == ")":
            prof -= 1
            if prof == 0:
                return j + 1
    return len(s)


def formula_para_latex(formula: str) -> str:
    s, out, i = formula, [], 0
    while i < len(s):
        if s.startswith("**", i):
            j = i + 2
            while j < len(s) and s[j] == " ":
                j += 1
            k = j + 1 if j < len(s) and s[j] in "+-" else j
            fim = None
            if k < len(s) and s[k] == "(":
                fim = _fim_grupo(s, k)
                expoente = s[j + 1:fim - 1] if k == j else s[j:fim]
            else:
                m = re.match(r"[A-Za-z_]\w*|\d+(?:\.\d+)?", s[k:])
                if m:
                    fim = k + m.end()
                    if m.group(0)[0].isalpha() and s[fim:fim + 1] == "(":
                        fim = _fim_grupo(s, fim)  # e**L(x,y) -> e^{L(x,y)}
                    expoente = s[j:fim]
            if fim is not None:
                out.append("^{" + formula_para_latex(expoente) + "}")
                i = fim
                continue
        out.append(s[i])
        i += 1
    s = "".join(out)

    while True:
        m = re.search(r"sqrt\s*\(", s)
        if not m:
            break
        abre = m.end() - 1
        fim = _fim_grupo(s, abre)
        s = s[:m.start()] + r"\sqrt{" + s[abre + 1:fim - 1] + "}" + s[fim:]

    s = re.sub(r"\*", r" \\cdot ", s)
    s = re.sub(r"\blog10\b", r"\\log_{10}", s)
    s = re.sub(r"\b(sin|cos|tan|exp|log)\b", r"\\\1", s)
    s = re.sub(r"\bpi\b", r"\\pi", s)
    return s


def js_json(obj) -> str:
    return json.dumps(obj).replace("</", "<\\/")


@st.cache_resource(show_spinner=False)
def carregar_plotly_js() -> str:
    """Plotly.js local, para o app funcionar sem internet.

    Procura primeiro em assets/plotly.min.js (ao lado deste arquivo) e, se não achar,
    no pacote Python 'plotly'. Devolve "" se nenhum dos dois existir.
    """
    arquivo = Path(__file__).resolve().parent / "assets" / "plotly.min.js"
    if arquivo.is_file():
        return arquivo.read_text(encoding="utf-8")
    try:
        from plotly.offline import get_plotlyjs
        return get_plotlyjs()
    except Exception:
        return ""


def hex_rgba(cor: str, alpha: float) -> str:
    r, g, b, _ = to_rgba(cor)
    return f"rgba({int(r * 255)},{int(g * 255)},{int(b * 255)},{alpha})"


def _num(serie):
    """Coluna -> números (aceita vírgula decimal, ex.: '-1,5'). Inválidos viram NaN."""
    if not pd.api.types.is_numeric_dtype(serie):
        serie = serie.astype(str).str.strip().str.replace(",", ".", regex=False)
    return pd.to_numeric(serie, errors="coerce")


def niveis_da_coluna(serie) -> list:
    """Valores distintos (ordenados) de uma coluna numérica. Ex.: [-1.0, 0.0, 1.0]."""
    v = _num(serie).to_numpy(dtype=float)
    return [float(n) for n in np.unique(np.round(v[np.isfinite(v)], 9))]


def ler_tabela(arquivo) -> pd.DataFrame:
    """Lê .xlsx ou .csv. No CSV detecta o separador (, ; ou tab) e a codificação (UTF-8 ou Latin-1),
    como nos CSVs exportados pelo Excel em português."""
    if arquivo.name.lower().endswith(".xlsx"):
        df = pd.read_excel(arquivo)
    else:
        bruto = arquivo.getvalue()
        try:
            texto = bruto.decode("utf-8-sig")
        except UnicodeDecodeError:
            texto = bruto.decode("latin-1")
        if not texto.strip():
            raise ValueError("o arquivo está vazio")
        cabecalho = next((l for l in texto.splitlines() if l.strip()), "")
        sep = max((",", ";", "\t"), key=cabecalho.count)
        df = pd.read_csv(io.StringIO(texto), sep=sep)
    df = df.dropna(how="all").dropna(axis=1, how="all")
    df.columns = [str(c).strip() for c in df.columns]
    if df.shape[1] < 2 or df.empty:
        raise ValueError("a tabela precisa ter pelo menos 2 colunas e 1 linha")
    return df


def fig_para_png(fig, credito: bool = True) -> bytes:
    marca = None
    if credito:
        marca = fig.text(0.995, -0.012, CREDITO_CURTO, ha="right", va="top",
                         fontsize=7, color="#8A8A8A", alpha=0.9)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
    if marca is not None:
        marca.remove()
    return buf.getvalue()


def secao(titulo):
    """Título de seção dentro de uma aba (escreve no contêiner atual)."""
    st.markdown(f'<div class="sec-title">{html.escape(titulo)}</div>', unsafe_allow_html=True)


def botao_png(png, nome):
    if png:
        st.download_button("Baixar figura (PNG, 300 dpi)", data=png, file_name=f"{nome}.png", mime="image/png")


# Menu lateral em três abas. Os contêineres de "Gráfico" são criados já na ordem em que aparecem.
tab_eq, tab_dados, tab_graf = st.sidebar.tabs(["Equação", "Dados", "Gráfico"])
c_vis = tab_graf.container()      # tipo de paleta, orientação, download
c_eixos = tab_graf.container()    # nomes e faixas dos eixos
c_escala = tab_graf.container()   # escala real
c_estilo = tab_graf.container()   # estilo avançado (expansíveis)

# Só no programa instalado (o launcher define RSM_EXE): botão para fechar o programa sem terminal.
if os.environ.get("RSM_EXE") == "1":
    st.sidebar.divider()
    st.sidebar.warning(
        "⚠️ **Fechar o navegador NÃO encerra o programa.** "
        "Clique em **Encerrar Programa** antes de fechar a aba para liberar o servidor local."
    )
    if st.sidebar.button(
        "Encerrar Programa",
        use_container_width=True,
        key="btn_encerrar",
        help="Fecha o Gerador RSM e libera o servidor local. "
             "Apenas fechar a aba do navegador NÃO encerra o programa.",
    ):
        st.markdown("## Programa encerrado\n\nVocê já pode fechar esta aba do navegador.")
        threading.Timer(1.5, lambda: os._exit(0)).start()
        st.stop()

# =========================================================================
# 0. PONTOS EXPERIMENTAIS (MENU LATERAL)
#    A tabela é lida ANTES dos sliders, porque os valores de cada coluna-fator
#    (ex.: t = -1, 0, 1) definem os únicos valores que o slider pode assumir.
# =========================================================================
df_pts = None
col_x = col_y = col_z = None
cor_pts = "#ef4444"        # cor dos pontos experimentais
tam_pts = 6                # tamanho dos pontos (diâmetro em px no Plotly; 6 = padrão)
mostrar_vars_legenda = True   # valores dos sliders na legenda dos pontos
mostrar_barras = False     # barras de distância ponto -> superfície
niveis_tabela = {}     # {coluna-fator: [níveis existentes na tabela]}
fatores_tabela = {}    # {coluna-fator: nível escolhido no slider}

with tab_dados:
    st.caption("Opcional: carregue medições reais para compará-las com o modelo.")
    uploaded_file = st.file_uploader("Excel ou CSV com os pontos reais", type=["csv", "xlsx"])
    if uploaded_file is not None:
        try:
            df_pts = ler_tabela(uploaded_file)
        except Exception as exc:
            df_pts = None
            st.error(
                f"Não foi possível ler o arquivo ({exc}). "
                "Use .csv ou .xlsx com os nomes das colunas na primeira linha."
            )
    if df_pts is not None:
        _cols = list(df_pts.columns)
        col_x = st.selectbox("Coluna X", _cols, index=0)
        col_y = st.selectbox("Coluna Y", _cols, index=1 if len(_cols) > 1 else 0)
        col_z = st.selectbox("Coluna Z (resposta)", _cols, index=len(_cols) - 1 if len(_cols) > 2 else 0)
        _restantes = [c for c in _cols if c not in (col_x, col_y, col_z)]
        _col_fatores = st.multiselect(
            "Colunas-fator (ex.: t)",
            _restantes,
            default=_restantes if len(_restantes) == 1 else [],
            help=(
                "Cada coluna escolhida vira um slider que só aceita os valores presentes na tabela. "
                "Os pontos exibidos são apenas as linhas que batem com os sliders. "
                "Se o nome da coluna for igual ao de uma variável da fórmula (ex.: t), "
                "o slider da fórmula passa a ser esse slider discreto."
            ),
        )
        for _c in _col_fatores:
            _niv = niveis_da_coluna(df_pts[_c])
            if _niv:
                niveis_tabela[_c] = _niv
            else:
                st.warning(f"A coluna '{_c}' não tem valores numéricos.")

        st.markdown("**Aparência dos pontos**")
        cor_pts = st.color_picker("Cor dos pontos", value="#ef4444", key="cor_pts")
        tam_pts = st.slider(
            "Tamanho dos pontos", min_value=2, max_value=30, value=6, step=1, key="tam_pts",
            help="Mesma escala nos três gráficos. O padrão é 6.",
        )
        mostrar_vars_legenda = st.checkbox(
            "Mostrar valores dos sliders na legenda",
            value=True,
            key="mostrar_vars_legenda",
            help="Escreve na legenda dos pontos o valor atual de cada variável dos sliders "
                 "(codificado e, se você definir a escala real, também o valor real).",
        )
        mostrar_barras = st.checkbox(
            "Barras de distância (ponto → superfície)",
            value=False,
            key="mostrar_barras",
            help=(
                "Desenha um segmento vertical entre cada ponto experimental e o valor que a "
                "superfície prevê naquele (x, y). O comprimento é a distância observado − modelo. "
                "Disponível nos gráficos 3D. Cor, espessura e estilo: 'Estilo dos traços'."
            ),
        )


def slider_com_valor(label, vmin, vmax, vdef, step, key, alvo=None):
    """Slider + campo numérico sincronizados: arraste OU digite o valor exato."""
    if alvo is None:
        alvo = tab_eq
    ss = st.session_state
    vmin, vmax, step = float(vmin), float(vmax), float(step)
    k_s, k_n = key, f"{key}_num"

    # estado único e dentro da faixa atual (a faixa pode ter sido editada)
    atual = ss[k_n] if k_n in ss else (ss[k_s] if k_s in ss else vdef)
    atual = float(np.clip(atual, vmin, vmax))
    ss[k_s] = atual
    ss[k_n] = atual

    def _slider_mudou():
        ss[k_n] = ss[k_s]

    def _campo_mudou():
        ss[k_s] = float(np.clip(ss[k_n], vmin, vmax))
        ss[k_n] = ss[k_s]

    casas = int(np.clip(-np.floor(np.log10(step)), 0, 6)) if step > 0 else 3
    c1, c2 = alvo.columns([5, 3])
    c1.slider(label, min_value=vmin, max_value=vmax, step=step, key=k_s, on_change=_slider_mudou)
    c2.number_input(
        "Valor", min_value=vmin, max_value=vmax, step=step, format=f"%.{max(casas, 4)}f",
        key=k_n, on_change=_campo_mudou,
        help="Digite o valor exato. Ele precisa estar dentro da faixa do slider "
             "(ajuste a faixa, se precisar de valores maiores ou menores).",
    )
    return float(ss[k_n])


def slider_nivel(nome, alvo=None):
    """Slider discreto: só aceita os níveis que existem na coluna `nome` da tabela."""
    if alvo is None:
        alvo = tab_eq
    niveis = niveis_tabela[nome]
    if len(niveis) == 1:
        alvo.caption(f"{nome}: nível único na tabela ({niveis[0]:g})")
        return niveis[0]

    ss = st.session_state
    k_s = f"nivel_{nome}_{abs(hash(tuple(niveis))) % 10**8}"
    k_n = f"{k_s}_num"
    if ss.get(k_s) not in niveis:
        ss[k_s] = niveis[0]
    ss[k_n] = ss[k_s]

    def _slider_mudou():
        ss[k_n] = ss[k_s]

    def _campo_mudou():  # valor digitado -> nível mais próximo que existe na tabela
        digitado = float(ss[k_n])
        proximo = min(niveis, key=lambda n: abs(n - digitado))
        ss[k_s] = proximo
        ss[k_n] = proximo

    c1, c2 = alvo.columns([5, 3])
    val = c1.select_slider(
        str(nome), options=niveis, format_func=lambda v: f"{v:g}", key=k_s, on_change=_slider_mudou,
    )
    c2.number_input(
        "Valor", min_value=float(niveis[0]), max_value=float(niveis[-1]),
        step=float(min(np.diff(niveis))), format="%g", key=k_n, on_change=_campo_mudou,
        help="Digite um valor: o app usa o nível mais próximo que existe na tabela.",
    )
    return val


def render_fatores_extras():
    """Colunas-fator que NÃO aparecem na fórmula: o slider só filtra os pontos."""
    extras = [c for c in niveis_tabela if c not in fatores_tabela]
    if not extras:
        return
    tab_eq.markdown("**Fatores da tabela (filtram os pontos)**")
    for c in extras:
        fatores_tabela[c] = slider_nivel(c)


# =========================================================================
# 1. ESCREVA SUA FUNÇÃO (MENU LATERAL)
# =========================================================================
tab_eq.caption("Escreva o modelo e ajuste os valores das variáveis.")

MODO_FORMULA = "Fórmula livre (estilo Desmos)"
MODO_TABELA = "Tabela de coeficientes (Jamovi)"

modo = tab_eq.radio(
    "Modo de entrada da equação",
    [MODO_FORMULA, MODO_TABELA],
    horizontal=False,
)

if "formula_input" not in st.session_state:
    st.session_state.formula_input = (
        "94.16 + 5.292*X - 1.417*Y + 3.361*X*Y + 0.023*W - 0.001*(W**2) - 0.019*X*W - 0.024*Y*W"
    )
if "auto_vars" not in st.session_state:
    st.session_state.auto_vars = {}

slider_values = {}
modo_formula = modo == MODO_FORMULA

z_limite = None

if modo_formula:
    EXEMPLO_COMPOSTA = (
        "L(x,y) = c0 + c1*x + c2*y + c3*x*y\n"
        "f(x,y) = e^L(x,y)/(1 - e^L(x,y))"
    )
    EXEMPLO_VALORES = {"c0": -1.0, "c1": 0.8, "c2": -0.5, "c3": 0.4}

    def carregar_exemplo():
        st.session_state.formula_input = EXEMPLO_COMPOSTA
        for nome_c, val_c in EXEMPLO_VALORES.items():
            st.session_state.auto_vars[nome_c] = {"min": -1.0, "max": 1.0, "step": 0.1, "value": val_c}
            st.session_state.pop(f"auto_slider_{nome_c}", None)  # slider recomeça do valor acima
        st.session_state.usar_limite_z = True
        st.session_state.limite_z = 10.0

    formula_input = tab_eq.text_area(
        "Definições (uma por linha)",
        key="formula_input",
        height=150,
        help=(
            "Defina funções e use umas dentro das outras, ex.:\n"
            "L(x,y) = c0 + c1*x + c2*y\n"
            "f(x,y) = e^L(x,y)/(1-e^L(x,y))\n"
            "A saída é a linha chamada Z ou, se não houver, a última linha. "
            "Letras desconhecidas (c0, c1, W...) viram sliders. Use * para multiplicar."
        ),
    )
    tab_eq.button("Carregar exemplo: e^L/(1-e^L)", on_click=carregar_exemplo, use_container_width=True)

    formula_calc = formula_input.replace("^", "**")
    if "__" in formula_calc:
        parsed, erro_formula = None, "o uso de '__' não é permitido na fórmula."
    else:
        try:
            parsed, erro_formula = parse_formula(formula_calc), None
        except ValueError as exc:
            parsed, erro_formula = None, str(exc)

    if parsed:
        for it in parsed["itens"]:
            expr_tex = formula_para_latex(it["expr"])
            if it["tipo"] == "func":
                tab_eq.latex(f"{it['nome']}({', '.join(it['args'])}) = {expr_tex}")
            elif it["tipo"] == "valor":
                tab_eq.latex(f"{it['nome']} = {expr_tex}")
            else:
                tab_eq.latex("Z = " + expr_tex)
    elif erro_formula:
        tab_eq.error(erro_formula)

    variaveis_detectadas = parsed["variaveis"] if parsed else []

    for v in variaveis_detectadas:
        if v not in st.session_state.auto_vars:
            st.session_state.auto_vars[v] = {"min": -1.0, "max": 1.0, "step": 0.1, "value": 0.0}

    if variaveis_detectadas:
        tab_eq.markdown("**Controles deslizantes**")
        for v in variaveis_detectadas:
            if v in niveis_tabela:  # variável da fórmula ligada a uma coluna da tabela
                val = slider_nivel(v)
                fatores_tabela[v] = val
                slider_values[v] = val
                continue
            cfg = st.session_state.auto_vars[v]
            val = slider_com_valor(
                v, cfg["min"], cfg["max"], cfg["value"], cfg["step"], key=f"auto_slider_{v}"
            )
            cfg["value"] = val
            slider_values[v] = val

            ajustar = (
                tab_eq.popover(f"Ajustar faixa de {v}", use_container_width=True)
                if hasattr(tab_eq, "popover")
                else tab_eq.expander(f"Ajustar faixa de {v}")
            )
            with ajustar:
                cfg["min"] = st.number_input(f"Mínimo de {v}", value=float(cfg["min"]), key=f"min_{v}")
                cfg["max"] = st.number_input(f"Máximo de {v}", value=float(cfg["max"]), key=f"max_{v}")
                cfg["step"] = st.number_input(
                    f"Passo de {v}", value=float(cfg["step"]), format="%.3f", key=f"step_{v}"
                )
    else:
        tab_eq.caption("Nenhuma variável extra detectada: a fórmula usa apenas x e y.")

    render_fatores_extras()

    # Útil para funções com polo (ex.: e^L/(1-e^L) explode quando L = 0)
    st.session_state.setdefault("usar_limite_z", False)
    st.session_state.setdefault("limite_z", 10.0)
    tab_eq.checkbox("Ocultar valores com |Z| acima de um limite", key="usar_limite_z")
    tab_eq.number_input(
        "Limite de |Z|", min_value=0.0, step=1.0, key="limite_z",
        disabled=not st.session_state.usar_limite_z,
    )
    if st.session_state.usar_limite_z:
        z_limite = float(st.session_state.limite_z)

    def eval_model(X, Y, s_vals):
        if erro_formula:
            raise ValueError(erro_formula)
        return avaliar_formula(parsed, X, Y, s_vals)

    eq_str = "\n".join(f"{(it['nome'] + ' = ') if it['nome'] else ''}{it['expr']}" if it["tipo"] != "func"
                       else f"{it['nome']}({', '.join(it['args'])}) = {it['expr']}"
                       for it in (parsed["itens"] if parsed else []))
    eq_str = eq_str.replace("**", "^")

else:
    tab_eq.subheader("Variáveis deslizantes extras")

    if "extra_vars" not in st.session_state:
        st.session_state.extra_vars = [
            {"id": "var_1", "label": "W", "min": -1.0, "max": 1.0, "step": 0.1, "value": 0.0}
        ]

    col_add, col_rem = tab_eq.columns(2)
    if col_add.button("➕ Variável"):
        num_vars = len(st.session_state.extra_vars) + 1
        nomes_sugeridos = ["A", "B", "C", "D", "E", "F"]
        novo_nome = nomes_sugeridos[num_vars - 2] if (num_vars - 2) < len(nomes_sugeridos) else f"V{num_vars}"
        st.session_state.extra_vars.append({
            "id": f"var_{num_vars}", "label": novo_nome, "min": -1.0, "max": 1.0, "step": 0.1, "value": 0.0
        })

    if col_rem.button("➖ Variável") and len(st.session_state.extra_vars) > 0:
        st.session_state.extra_vars.pop()

    tab_eq.markdown("**Parâmetros e intervalos**")
    for v_config in st.session_state.extra_vars:
        with tab_eq.expander(f"Configurar {v_config['label']}", expanded=True):
            new_label = st.text_input("Nome da variável na fórmula", value=v_config["label"], key=f"label_{v_config['id']}")
            v_config["label"] = new_label.strip()

            col_min, col_max = st.columns(2)
            v_config["min"] = col_min.number_input("Mínimo", value=float(v_config["min"]), key=f"min_{v_config['id']}")
            v_config["max"] = col_max.number_input("Máximo", value=float(v_config["max"]), key=f"max_{v_config['id']}")
            v_config["step"] = st.number_input("Passo (step)", value=float(v_config["step"]), format="%.3f", key=f"step_{v_config['id']}")

            if v_config["label"] in niveis_tabela:  # ligada a uma coluna da tabela
                val_atual = slider_nivel(v_config["label"], alvo=st)
                fatores_tabela[v_config["label"]] = val_atual
            else:
                val_atual = slider_com_valor(
                    f"Seletor ({v_config['label']})",
                    v_config["min"], v_config["max"], v_config["value"], v_config["step"],
                    key=f"slider_{v_config['id']}", alvo=st,
                )
                v_config["value"] = val_atual
            slider_values[v_config["label"]] = val_atual

    render_fatores_extras()

    tab_eq.subheader("Coeficientes do Jamovi")
    b0 = tab_eq.number_input("Intercepto / constante (b0)", value=94.160, format="%.4f")
    b1 = tab_eq.number_input("Coeficiente fator X (b1)", value=5.292, format="%.4f")
    b2 = tab_eq.number_input("Coeficiente fator Y (b2)", value=-1.417, format="%.4f")
    b12 = tab_eq.number_input("Interação X * Y (b12)", value=3.361, format="%.4f")
    b11 = tab_eq.number_input("Quadrático X² (b11)", value=0.000, format="%.4f")
    b22 = tab_eq.number_input("Quadrático Y² (b22)", value=0.000, format="%.4f")

    coeff_sliders = {}
    for v_config in st.session_state.extra_vars:
        v_name = v_config["label"]
        tab_eq.markdown(f"**Termos da variável ({v_name})**")
        bw = tab_eq.number_input(f"Coeficiente ({v_name})", value=0.023, format="%.4f", key=f"b_{v_config['id']}")
        bw2 = tab_eq.number_input(f"Quadrático ({v_name}²)", value=-0.0010, format="%.4f", key=f"b2_{v_config['id']}")
        bw3 = tab_eq.number_input(f"Cúbico ({v_name}³)", value=0.00001, format="%.5f", key=f"b3_{v_config['id']}")
        bxw = tab_eq.number_input(f"Interação X * {v_name}", value=-0.019, format="%.4f", key=f"bx_{v_config['id']}")
        byw = tab_eq.number_input(f"Interação Y * {v_name}", value=-0.024, format="%.4f", key=f"by_{v_config['id']}")

        coeff_sliders[v_name] = {"b": bw, "b2": bw2, "b3": bw3, "bx": bxw, "by": byw}

    def eval_model(X, Y, s_vals):
        z = b0 + b1 * X + b2 * Y + b12 * X * Y + b11 * (X ** 2) + b22 * (Y ** 2)
        for v_name, val in s_vals.items():
            if v_name in coeff_sliders:
                c = coeff_sliders[v_name]
                z += c["b"] * val + c["b2"] * (val ** 2) + c["b3"] * (val ** 3) + c["bx"] * X * val + c["by"] * Y * val
        return z

    eq_str = f"Z = {b0:.2f} + ({b1:.2f})·X + ({b2:.2f})·Y + ({b12:.2f})·X·Y"
    for v_config in st.session_state.extra_vars:
        eq_str += f" + f({v_config['label']})"


# =========================================================================
# 2. CONFIGURAÇÕES DO GRÁFICO (BARRA LATERAL)
# =========================================================================

with c_eixos:
    secao("Nomes dos eixos")
    label_x = st.text_input("Eixo X", value="Quantidade (Q_cod)")
    label_y = st.text_input("Eixo Y", value="Temperatura (T_cod)")
    label_z = st.text_input("Resposta Z", value="Rendimento (%)")

with c_eixos:
    secao("Faixa dos eixos (valores codificados)")
    c1, c2 = st.columns(2)
    x_min = c1.number_input("Mínimo X", value=-1.0)
    x_max = c2.number_input("Máximo X", value=1.0)
    y_min = c1.number_input("Mínimo Y", value=-1.0)
    y_max = c2.number_input("Máximo Y", value=1.0)

# -------------------------------------------------------------------------
# ESTILO DOS EIXOS
# -------------------------------------------------------------------------
STYLE_DEFAULTS = {
    "ax_font": "sans-serif",
    "ax_label_size": 12,
    "ax_tick_size": 10,
    "ax_label_bold": True,
    "ax_label_color": "#111111",
    "ax_tick_color": "#262626",
    "ax_line_width": 1.1,
    "ax_tick_dir": "Para fora",
    "ax_ticks_mode": "Automático",
    "ax_ticks_n": 5,
    "ax_decimals": "Auto",
    "ax_minor": False,
    "ax_frame": True,
    "ax_grid_on": True,
    "ax_grid_style": "Sólida",
    "ax_grid_color": "#BDBDBD",
    "ax_grid_alpha": 0.6,
    "ax_grid_width": 0.7,
    "ax_pane_on": True,
    "ax_pane_color": "#F2F2F2",
    "ax_fig_bg": "#ffffff",
    # linhas dos eixos
    "ax_line_color": "#262626",
    "ax_line_style": "Sólida",
    "ax_tick_len": 5.5,
    # traços do gráfico: barras de distância e linhas de contorno
    "tr_bar_color": "#111111",
    "tr_bar_width": 1.4,
    "tr_bar_style": "Sólida",
    "tr_cont_color": "#111111",
    "tr_cont_width": 0.8,
    "tr_cont_style": "Sólida",
}

PRESETS = {
    "Padrão (Claro alto contraste)": {},
    "Publicação (serifada, alta legibilidade)": {
        "ax_font": "serif", "ax_label_size": 12, "ax_tick_size": 10,
        "ax_label_color": "#000000", "ax_tick_color": "#000000",
        "ax_line_width": 1.2, "ax_tick_dir": "Para dentro", "ax_minor": True,
        "ax_grid_on": False, "ax_pane_on": False,
        "ax_line_color": "#000000", "tr_cont_color": "#000000",
    },
    "Minimalista": {
        "ax_label_size": 10, "ax_tick_size": 8, "ax_line_width": 0.8,
        "ax_frame": False, "ax_grid_style": "Tracejada", "ax_grid_alpha": 0.4,
        "ax_pane_on": False,
    },
    "Escuro (Alto contraste)": {
        "ax_label_color": "#F5F5F5", "ax_tick_color": "#E0E0E0",
        "ax_grid_color": "#4D4D4D", "ax_grid_alpha": 0.6,
        "ax_pane_color": "#1E1E1E", "ax_fig_bg": "#141414",
        "ax_line_color": "#E0E0E0", "tr_bar_color": "#F5F5F5", "tr_cont_color": "#F5F5F5",
    },
}


def aplicar_preset():
    nome = st.session_state.get("ax_preset", "Padrão (Claro alto contraste)")
    st.session_state.update({**STYLE_DEFAULTS, **PRESETS.get(nome, {})})


for _k, _v in STYLE_DEFAULTS.items():
    st.session_state.setdefault(_k, _v)

FONTES = {"sans-serif": "Sem serifa", "serif": "Com serifa", "monospace": "Monoespaçada"}
ESTILOS_LINHA = {"Sólida": "-", "Tracejada": "--", "Pontilhada": ":", "Traço-ponto": "-."}
DASH_PLOTLY = {"Sólida": "solid", "Tracejada": "dash", "Pontilhada": "dot", "Traço-ponto": "dashdot"}
DIRECOES = {"Para fora": "out", "Para dentro": "in", "Ambos": "inout"}

with c_estilo.expander(":material/tune: Estilo dos eixos"):
    st.selectbox(
        "Predefinição",
        list(PRESETS),
        key="ax_preset",
        on_change=aplicar_preset,
    )

    st.markdown("**Texto e Cores**")
    st.selectbox("Fonte", list(FONTES), format_func=FONTES.get, key="ax_font")
    st.slider("Tamanho do nome do eixo", 6, 24, key="ax_label_size")
    st.slider("Tamanho dos números", 6, 20, key="ax_tick_size")
    st.checkbox("Nome do eixo em negrito", key="ax_label_bold")
    cc1, cc2 = st.columns(2)
    cc1.color_picker("Cor do nome", key="ax_label_color")
    cc2.color_picker("Cor dos números", key="ax_tick_color")

    st.markdown("**Linhas e marcações**")
    st.slider("Espessura da linha do eixo", 0.5, 4.0, step=0.1, key="ax_line_width")
    lc1, lc2 = st.columns(2)
    lc1.color_picker("Cor da linha do eixo", key="ax_line_color")
    lc2.selectbox("Estilo da linha (só 2D)", list(ESTILOS_LINHA), key="ax_line_style")
    st.slider("Comprimento das marcações", 2.0, 14.0, step=0.5, key="ax_tick_len")
    st.selectbox("Direção das marcações", list(DIRECOES), key="ax_tick_dir")
    st.selectbox("Quantidade de marcações", ["Automático", "Personalizada"], key="ax_ticks_mode")
    st.slider(
        "Número de marcações", 3, 11, key="ax_ticks_n",
        disabled=st.session_state.ax_ticks_mode == "Automático",
    )
    st.selectbox("Casas decimais nos números", ["Auto", 0, 1, 2, 3, 4], key="ax_decimals")
    st.checkbox("Marcas menores (somente 2D)", key="ax_minor")
    st.checkbox("Moldura completa (somente 2D)", key="ax_frame")

    st.markdown("**Grade**")
    st.checkbox("Mostrar grade", key="ax_grid_on")
    _g_off = not st.session_state.ax_grid_on
    st.selectbox("Estilo da grade", list(ESTILOS_LINHA), key="ax_grid_style", disabled=_g_off)
    g1, g2 = st.columns(2)
    g1.color_picker("Cor da grade", key="ax_grid_color", disabled=_g_off)
    g2.slider("Opacidade", 0.05, 1.0, step=0.05, key="ax_grid_alpha", disabled=_g_off)
    st.slider("Espessura da grade", 0.2, 3.0, step=0.1, key="ax_grid_width", disabled=_g_off)

    st.markdown("**Fundo**")
    st.checkbox("Painéis de fundo no 3D", key="ax_pane_on")
    p1, p2 = st.columns(2)
    p1.color_picker("Cor dos painéis", key="ax_pane_color", disabled=not st.session_state.ax_pane_on)
    p2.color_picker("Fundo da figura", key="ax_fig_bg")

    if st.button("Restaurar estilo padrão", use_container_width=True):
        st.session_state.update(STYLE_DEFAULTS)
        st.rerun()

with c_estilo.expander(":material/show_chart: Estilo dos traços"):
    st.markdown("**Barras de distância** (gráficos 3D)")
    st.caption("Ative as barras em 'Pontos experimentais (tabela)'.")
    tb1, tb2 = st.columns(2)
    tb1.color_picker("Cor das barras", key="tr_bar_color")
    tb2.selectbox("Estilo das barras", list(ESTILOS_LINHA), key="tr_bar_style")
    st.slider("Espessura das barras", 0.5, 6.0, step=0.1, key="tr_bar_width")

    st.markdown("**Linhas de contorno** (gráfico 2D)")
    tc1, tc2 = st.columns(2)
    tc1.color_picker("Cor do contorno", key="tr_cont_color")
    tc2.selectbox("Estilo do contorno", list(ESTILOS_LINHA), key="tr_cont_style")
    st.slider("Espessura do contorno", 0.3, 3.0, step=0.1, key="tr_cont_width")

S = {k: st.session_state[k] for k in STYLE_DEFAULTS}

# -------------------------------------------------------------------------
# ESCALA REAL
# -------------------------------------------------------------------------
vars_slider = {**slider_values, **fatores_tabela}   # {variável: valor codificado atual}
real_vars = {}   # {variável: {"min", "max", "un"}}  (preenchido abaixo, se o usuário definir)
real_cfg = {
    "x": {"min": 0.0, "max": 1.0, "label": ""},
    "y": {"min": 0.0, "max": 1.0, "label": ""},
}
pontos_em_real = False
with c_escala:
    secao("Escala real (segunda escala)")
    usar_escala_real = st.checkbox("Mostrar escala real além da codificada", value=False)
    if usar_escala_real and df_pts is not None:
        pontos_em_real = st.checkbox("Colunas X e Y da tabela estão na escala real", value=False)
    if usar_escala_real:
        st.markdown("**Eixo X**")
        real_cfg["x"]["label"] = st.text_input("Nome da escala real de X", value="ξ₁ Quantidade (real)", key="real_label_x")
        rx1, rx2 = st.columns(2)
        real_cfg["x"]["min"] = rx1.number_input("Mínimo", value=0.0, format="%.4f", key="real_min_x")
        real_cfg["x"]["max"] = rx2.number_input("Máximo", value=100.0, format="%.4f", key="real_max_x")

        st.markdown("**Eixo Y**")
        real_cfg["y"]["label"] = st.text_input("Nome da escala real de Y", value="ξ₂ Temperatura (real)", key="real_label_y")
        ry1, ry2 = st.columns(2)
        real_cfg["y"]["min"] = ry1.number_input("Mínimo", value=50.0, format="%.4f", key="real_min_y")
        real_cfg["y"]["max"] = ry2.number_input("Máximo", value=200.0, format="%.4f", key="real_max_y")

        if vars_slider:
            st.markdown("**Variáveis dos sliders**")
            st.caption(
                "Informe o mínimo e o máximo reais (codificado −1 e +1) para exibir o valor real na legenda. "
                "X_cod = (X − X̄) / ((X_max − X_min)/2), com X̄ = (X_max + X_min)/2."
            )
            for _nome in vars_slider:
                if st.checkbox(f"Definir escala real de {_nome}", value=False, key=f"real_on_{_nome}"):
                    rv1, rv2 = st.columns(2)
                    _rmin = rv1.number_input(f"Mínimo real de {_nome} (−1)", value=0.0, format="%.4f", key=f"real_min_{_nome}")
                    _rmax = rv2.number_input(f"Máximo real de {_nome} (+1)", value=100.0, format="%.4f", key=f"real_max_{_nome}")
                    _un = st.text_input(f"Unidade de {_nome} (opcional)", value="", key=f"real_un_{_nome}")
                    real_vars[_nome] = {"min": float(_rmin), "max": float(_rmax), "un": _un.strip()}


def cod_para_real(v, eixo):
    v = np.asarray(v, dtype=float)
    cod_min = x_min if eixo == "x" else y_min
    cod_max = x_max if eixo == "x" else y_max
    cfg = real_cfg[eixo]
    if np.isclose(cod_max, cod_min):
        return np.full_like(v, cfg["min"], dtype=float)
    return cfg["min"] + (v - cod_min) * (cfg["max"] - cfg["min"]) / (cod_max - cod_min)


def real_para_cod(v, eixo):
    v = np.asarray(v, dtype=float)
    cod_min = x_min if eixo == "x" else y_min
    cod_max = x_max if eixo == "x" else y_max
    cfg = real_cfg[eixo]
    if np.isclose(cfg["max"], cfg["min"]):
        return np.full_like(v, cod_min, dtype=float)
    return cod_min + (v - cfg["min"]) * (cod_max - cod_min) / (cfg["max"] - cfg["min"])


def ticks_bonitos(vmin, vmax, n=None):
    import math
    if n:
        return [round(float(t), 3) for t in np.linspace(vmin, vmax, int(n))]
    inteiros = [float(k) for k in range(math.ceil(vmin), math.floor(vmax) + 1)]
    ticks = sorted(set([round(float(vmin), 3), round(float(vmax), 3)] + inteiros))
    if len(ticks) > 9:
        ticks = [round(float(t), 3) for t in np.linspace(vmin, vmax, 7)]
    return ticks


def var_cod_para_real(v_cod, r_min, r_max):
    """X = X̄ + X_cod · (X_max − X_min)/2, com X̄ = (X_max + X_min)/2  (inversa de X_cod = (X − X̄)/((X_max − X_min)/2))."""
    x_bar = (r_max + r_min) / 2.0
    return x_bar + v_cod * (r_max - r_min) / 2.0


def rotulo_pontos(para_plotly=False):
    """Legenda dos pontos: nome + valor (codificado e real) de cada variável dos sliders."""
    base = "Pontos Experimentais"
    if not mostrar_vars_legenda or not vars_slider:
        return base
    linhas = []
    for nome, v in vars_slider.items():
        txt = f"{nome} = {v:.6g}"
        cfg_r = real_vars.get(nome)
        if cfg_r:
            r = var_cod_para_real(v, cfg_r["min"], cfg_r["max"])
            un = f" {cfg_r['un']}" if cfg_r["un"] else ""
            txt += f" (real: {r:.6g}{un})"
        linhas.append(txt)
    if para_plotly:
        return base + "<br>" + "<br>".join(html.escape(l) for l in linhas)
    return base + "\n" + "\n".join(linhas)


# -------------------------------------------------------------------------
# PONTOS EXPERIMENTAIS: só entram as linhas cujos fatores (ex.: t) batem
# com o valor atual dos sliders. Ex.: t = -1 -> as 4 respostas de cada (x, y)
# com t = -1; ao mover para t = 1, aparecem as outras 4.
# -------------------------------------------------------------------------
df_view = None
if df_pts is not None:
    mascara = np.ones(len(df_pts), dtype=bool)
    for nome_f, val_f in fatores_tabela.items():
        mascara &= np.isclose(_num(df_pts[nome_f]).to_numpy(dtype=float), val_f)
    df_view = df_pts[mascara]

    _px = _num(df_view[col_x]).to_numpy(dtype=float)
    _py = _num(df_view[col_y]).to_numpy(dtype=float)
    pts_x = real_para_cod(_px, "x") if pontos_em_real else _px
    pts_y = real_para_cod(_py, "y") if pontos_em_real else _py
    pts_z = _num(df_view[col_z]).to_numpy(dtype=float)

# -------------------------------------------------------------------------
# MODO DE EXIBIÇÃO
# -------------------------------------------------------------------------
VISOES = {
    "Superfície 3D (RSM)": "Superfície 3D",
    "Contorno 2D (Contour)": "Contorno 2D",
    "Superfície 3D Interativa (estilo Desmos)": "3D interativa",
}
with seletor_grafico:
    graph_view = st.radio(
        "Tipo de gráfico", list(VISOES), format_func=VISOES.get,
        horizontal=True, key="graph_view", label_visibility="collapsed",
    )

with c_vis:
    secao("Visualização")
    cmap_choice = st.selectbox(
        "Paleta de cores",
        ["viridis", "plasma", "magma", "cividis", "turbo", "coolwarm", "YlGnBu", "jet"],
    )
    paleta_invertida = st.checkbox("Inverter paleta", value=False)
    trocar_eixos = st.checkbox(
        "Trocar orientação (X ↔ Y)",
        value=False,
        help="Troca quais variáveis ficam no eixo X e no eixo Y do gráfico, "
             "sem precisar mexer na fórmula. Rótulos, faixas, escala real e "
             "pontos experimentais acompanham a troca.",
    )
    if graph_view == "Contorno 2D (Contour)":
        contour_levels = st.slider("Níveis do contorno", 6, 30, 15)
        contour_labels = st.checkbox("Valores nas linhas de contorno", value=True)
    else:
        contour_levels, contour_labels = 15, True
    gerar_png = st.checkbox(
        "Habilitar download da figura (PNG)",
        value=False,
        key="gerar_png",
        help="Gera um PNG de 300 dpi dos gráficos 3D e de contorno estáticos. Deixa a atualização "
             "um pouco mais lenta, então ative só quando quiser salvar. No gráfico 3D interativo, "
             "use o ícone de câmera que aparece sobre o gráfico.",
    )
    incluir_credito = st.checkbox(
        "Incluir crédito nas figuras",
        value=True,
        key="incluir_credito",
        help="Adiciona uma pequena marca (Gerador RSM · Francisquini & Oliveira) no canto do gráfico interativo "
             "e das figuras baixadas em PNG.",
    )

CMAP_TO_PLOTLY = {
    "viridis": "Viridis", "plasma": "Plasma", "magma": "Magma", "cividis": "Cividis",
    "turbo": "Turbo", "coolwarm": "RdBu", "YlGnBu": "YlGnBu", "jet": "Jet",
}
cmap_mpl = cmap_choice + ("_r" if paleta_invertida else "")

# -------------------------------------------------------------------------
# PARÂMETROS DERIVADOS DO ESTILO
# -------------------------------------------------------------------------
LABEL_WEIGHT = "bold" if S["ax_label_bold"] else "normal"
TICKS_N = int(S["ax_ticks_n"]) if S["ax_ticks_mode"] == "Personalizada" else None
DECIMAIS = None if S["ax_decimals"] == "Auto" else int(S["ax_decimals"])
GRID_LS = ESTILOS_LINHA[S["ax_grid_style"]]
TICK_DIR = DIRECOES[S["ax_tick_dir"]]
FUNDO = S["ax_fig_bg"]

MPL_RC = {
    "font.family": S["ax_font"],
    "text.color": S["ax_label_color"],
    "figure.facecolor": FUNDO,
    "savefig.facecolor": FUNDO,
    "axes.facecolor": FUNDO,
    "axes.edgecolor": S["ax_line_color"],
    "axes.linewidth": S["ax_line_width"],
    "axes.labelcolor": S["ax_label_color"],
    "xtick.color": S["ax_tick_color"],
    "ytick.color": S["ax_tick_color"],
    "xtick.labelsize": S["ax_tick_size"],
    "ytick.labelsize": S["ax_tick_size"],
    "grid.color": S["ax_grid_color"],
    "grid.alpha": S["ax_grid_alpha"],
    "grid.linestyle": GRID_LS,
    "grid.linewidth": S["ax_grid_width"],
}


def estilo_ticks_2d(a, maiores_e_menores=True):
    a.tick_params(
        axis="both", which="major",
        labelsize=S["ax_tick_size"], color=S["ax_line_color"], labelcolor=S["ax_tick_color"],
        direction=TICK_DIR, width=S["ax_line_width"], length=S["ax_tick_len"],
    )
    for sp in a.spines.values():
        sp.set_linewidth(S["ax_line_width"])
        sp.set_color(S["ax_line_color"])
        sp.set_linestyle(ESTILOS_LINHA[S["ax_line_style"]])
    if DECIMAIS is not None:
        fmt = FormatStrFormatter(f"%.{DECIMAIS}f")
        a.xaxis.set_major_formatter(fmt)
        a.yaxis.set_major_formatter(fmt)
    if maiores_e_menores and S["ax_minor"]:
        a.minorticks_on()
        a.tick_params(
            axis="both", which="minor", color=S["ax_line_color"],
            direction=TICK_DIR, width=S["ax_line_width"] * 0.7, length=S["ax_tick_len"] * 0.5,
        )


def estilo_eixos_3d(ax):
    tick_rgba = to_rgba(S["ax_line_color"])
    grid_rgba = to_rgba(S["ax_grid_color"], S["ax_grid_alpha"])
    pane_rgba = to_rgba(S["ax_pane_color"]) if S["ax_pane_on"] else (1, 1, 1, 0)

    for eixo in (ax.xaxis, ax.yaxis, ax.zaxis):
        eixo.set_pane_color(pane_rgba)
        try:
            eixo._axinfo["axisline"].update({"color": tick_rgba, "linewidth": S["ax_line_width"]})
            eixo._axinfo["grid"].update(
                {"color": grid_rgba, "linewidth": S["ax_grid_width"], "linestyle": GRID_LS}
            )
        except (AttributeError, KeyError):
            pass
        if DECIMAIS is not None:
            eixo.set_major_formatter(FormatStrFormatter(f"%.{DECIMAIS}f"))

    ax.grid(S["ax_grid_on"])
    for nome in ("x", "y", "z"):
        ax.tick_params(
            axis=nome, labelsize=S["ax_tick_size"],
            colors=S["ax_tick_color"], labelcolor=S["ax_tick_color"],
            width=S["ax_line_width"],
        )
    if TICKS_N:
        ax.zaxis.set_major_locator(MaxNLocator(nbins=TICKS_N - 1, steps=[1, 2, 2.5, 5, 10]))


def estilo_colorbar(cb, rotulo=None):
    cb.ax.tick_params(labelsize=S["ax_tick_size"], colors=S["ax_tick_color"], labelcolor=S["ax_tick_color"])
    cb.outline.set_edgecolor(S["ax_line_color"])
    cb.outline.set_linewidth(S["ax_line_width"])
    if rotulo:
        cb.set_label(rotulo, fontsize=S["ax_label_size"], color=S["ax_label_color"], fontweight=LABEL_WEIGHT)


# =========================================================================
# 3. ÁREA PRINCIPAL — CÁLCULO E GRÁFICO
# =========================================================================
area_modelo.markdown("## Modelo utilizado")

_conds = {**slider_values, **fatores_tabela}
if _conds:
    conds_html = "".join(
        f'<span class="cond"><b>{html.escape(str(k))}</b>{v:.2f}</span>' for k, v in _conds.items()
    )
    conds_html = f'<div class="conds">{conds_html}</div>'
else:
    conds_html = '<div class="none">Nenhuma variável extra.</div>'

area_modelo.markdown(
    f'<div class="model-card"><div class="eq">{html.escape(eq_str).replace(chr(10), "<br>")}</div>{conds_html}</div>',
    unsafe_allow_html=True,
)

if df_view is not None:
    _filtro = ", ".join(f"{k} = {v:g}" for k, v in fatores_tabela.items())
    area_modelo.caption(
        f"Pontos experimentais exibidos: {len(df_view)} de {len(df_pts)}"
        + (f" ({_filtro})" if _filtro else "")
    )
    if len(df_view) == 0:
        area_grafico.warning("Nenhuma linha da tabela corresponde aos valores atuais dos sliders.")
    else:
        with area_modelo.expander("Ver os pontos exibidos"):
            st.dataframe(df_view, use_container_width=True)

xi = np.linspace(x_min, x_max, 100)
yi = np.linspace(y_min, y_max, 100)
xi_grid, yi_grid = np.meshgrid(xi, yi)

try:
    with np.errstate(all="ignore"):
        zi_grid = eval_model(xi_grid, yi_grid, slider_values)
        zi_grid = np.broadcast_to(zi_grid, xi_grid.shape).astype(float)
        zi_grid = np.where(np.isfinite(zi_grid), zi_grid, np.nan)
        if z_limite is not None:
            zi_grid = np.where(np.abs(zi_grid) > z_limite, np.nan, zi_grid)
except Exception as e:
    area_grafico.error(f"Erro no cálculo da fórmula: {e}")
    st.stop()

if not np.isfinite(zi_grid).any():
    area_grafico.error(
        "A fórmula não gerou nenhum valor finito nessa faixa de X e Y "
        "(divisão por zero? limite de |Z| baixo demais?). Ajuste os sliders ou o limite."
    )
    st.stop()

# -------------------------------------------------------------------------
# DISTÂNCIA PONTO -> SUPERFÍCIE (feita ANTES da troca X<->Y: usa o x,y originais)
# -------------------------------------------------------------------------
pts_zmod = None   # Z previsto pelo modelo em cada ponto exibido (NaN = fora do domínio/limite)
if df_view is not None and len(df_view) > 0:
    try:
        with np.errstate(all="ignore"):
            pts_zmod = np.broadcast_to(eval_model(pts_x, pts_y, slider_values), pts_x.shape).astype(float)
            pts_zmod = np.where(np.isfinite(pts_zmod), pts_zmod, np.nan)
            if z_limite is not None:
                pts_zmod = np.where(np.abs(pts_zmod) > z_limite, np.nan, pts_zmod)
    except Exception:
        pts_zmod = None

if mostrar_barras and pts_zmod is not None:
    _dist = pts_z - pts_zmod
    if np.isfinite(_dist).any():
        _m1, _m2, _m3 = area_modelo.columns(3)
        _m1.metric("Média absoluta (obs − modelo)", f"{np.nanmean(np.abs(_dist)):.3g}")
        _m2.metric("RMSE", f"{np.sqrt(np.nanmean(_dist ** 2)):.3g}")
        _m3.metric("Distância máxima", f"{np.nanmax(np.abs(_dist)):.3g}")
if mostrar_barras and graph_view == "Contorno 2D (Contour)":
    area_modelo.caption("As barras de distância aparecem apenas nos gráficos 3D (no contorno não há eixo Z).")

# -------------------------------------------------------------------------
# TROCA DE ORIENTAÇÃO (X <-> Y) — só afeta a exibição, não a fórmula
# -------------------------------------------------------------------------
if trocar_eixos:
    # grades: o eixo horizontal passa a ser o antigo Y (e vice-versa)
    xi, yi = yi, xi
    xi_grid, yi_grid, zi_grid = yi_grid.T, xi_grid.T, zi_grid.T
    # rótulos e faixas codificadas
    label_x, label_y = label_y, label_x
    x_min, y_min = y_min, x_min
    x_max, y_max = y_max, x_max
    # escala real (cod_para_real / real_para_cod leem estas variáveis)
    real_cfg["x"], real_cfg["y"] = real_cfg["y"], real_cfg["x"]
    # pontos experimentais
    if df_pts is not None:
        pts_x, pts_y = pts_y, pts_x


# -------------------------------------------------------------------------
# A. SUPERFÍCIE 3D ESTÁTICA (RSM)
# -------------------------------------------------------------------------
def figura_superficie_3d():
    if usar_escala_real:
        fig = plt.figure(figsize=(14, 10.5))
        fig.subplots_adjust(left=0.02, right=0.88, bottom=0.05, top=0.97)
    else:
        fig = plt.figure(figsize=(10, 8))
        fig.subplots_adjust(left=0.08, right=0.85, bottom=0.18, top=0.92)

    ax = fig.add_subplot(111, projection="3d")
    ax.view_init(elev=30, azim=-60)
    if usar_escala_real:
        ax.set_box_aspect(None, zoom=0.84)

    surf = ax.plot_surface(xi_grid, yi_grid, zi_grid, cmap=cmap_mpl, edgecolor="none", alpha=0.88)

    if df_pts is not None:
        if mostrar_barras and pts_zmod is not None:
            _primeira = True
            for _x, _y, _zo, _zm in zip(pts_x, pts_y, pts_z, pts_zmod):
                if np.isfinite(_zo) and np.isfinite(_zm):
                    ax.plot(
                        [_x, _x], [_y, _y], [_zo, _zm], color=S["tr_bar_color"], linewidth=S["tr_bar_width"],
                        linestyle=ESTILOS_LINHA[S["tr_bar_style"]], zorder=5,
                        label="Distância ponto–superfície" if _primeira else None,
                    )
                    _primeira = False
        ax.scatter(pts_x, pts_y, pts_z, color=cor_pts, s=50 * (tam_pts / 6) ** 2, label=rotulo_pontos(), edgecolors="#ffffff", linewidths=0.8)
        ax.legend(
            fontsize=S["ax_tick_size"], labelcolor=S["ax_label_color"],
            facecolor=FUNDO, edgecolor=S["ax_tick_color"],
        )

    ax.set_xlabel(label_x, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=7)
    ax.set_ylabel(label_y, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=7)
    ax.set_zlabel(label_z, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=10)

    ax.set_xticks(ticks_bonitos(x_min, x_max, TICKS_N))
    ax.set_yticks(ticks_bonitos(y_min, y_max, TICKS_N))
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    estilo_eixos_3d(ax)

    z0, _ = ax.get_zlim()
    dx = x_max - x_min or 1.0
    dy = y_max - y_min or 1.0

    if usar_escala_real:
        cor_linha = S["ax_line_color"]
        cor_nome = S["ax_label_color"]
        lw = S["ax_line_width"]

        distancia_offset = 0.35
        y_regua_x = y_min - distancia_offset * dy
        x_regua_y = x_max + distancia_offset * dx
        z_regua = z0

        tick_len_y = dy * 0.035
        tick_len_x = dx * 0.035

        tx_real = np.linspace(real_cfg["x"]["min"], real_cfg["x"]["max"], TICKS_N or 5)
        tx_cod = real_para_cod(tx_real, "x")
        mask_x = (tx_cod >= x_min - 1e-6) & (tx_cod <= x_max + 1e-6)

        ax.plot([x_min, x_max], [y_regua_x, y_regua_x], [z_regua, z_regua], color=cor_linha, linewidth=lw * 1.4, clip_on=False)

        for cx, rx in zip(tx_cod[mask_x], tx_real[mask_x]):
            ax.plot([cx, cx], [y_regua_x - tick_len_y, y_regua_x + tick_len_y], [z_regua, z_regua], color=cor_linha, linewidth=lw, clip_on=False)
            txt = f"{rx:.{DECIMAIS}f}" if DECIMAIS is not None else f"{rx:g}"
            ax.text(float(cx), y_regua_x - tick_len_y * 1.8, z_regua, txt,
                    fontsize=S["ax_tick_size"], color=S["ax_tick_color"], ha="center", va="top", clip_on=False)

        nome_regua_x = real_cfg["x"]["label"] or "Escala Real X"
        ax.text(
            (x_min + x_max) / 2, y_regua_x - tick_len_y * 4.2, z_regua, nome_regua_x,
            fontsize=S["ax_label_size"], color=cor_nome, ha="center", va="top",
            fontweight=LABEL_WEIGHT, clip_on=False, zdir=(1, 0, 0), rotation_mode="anchor",
        )

        ty_real = np.linspace(real_cfg["y"]["min"], real_cfg["y"]["max"], TICKS_N or 5)
        ty_cod = real_para_cod(ty_real, "y")
        mask_y = (ty_cod >= y_min - 1e-6) & (ty_cod <= y_max + 1e-6)

        ax.plot([x_regua_y, x_regua_y], [y_min, y_max], [z_regua, z_regua], color=cor_linha, linewidth=lw * 1.4, clip_on=False)

        for cy, ry in zip(ty_cod[mask_y], ty_real[mask_y]):
            ax.plot([x_regua_y - tick_len_x, x_regua_y + tick_len_x], [cy, cy], [z_regua, z_regua], color=cor_linha, linewidth=lw, clip_on=False)
            txt = f"{ry:.{DECIMAIS}f}" if DECIMAIS is not None else f"{ry:g}"
            ax.text(x_regua_y + tick_len_x * 1.8, float(cy), z_regua, txt,
                    fontsize=S["ax_tick_size"], color=S["ax_tick_color"], ha="left", va="center", clip_on=False)

        nome_regua_y = real_cfg["y"]["label"] or "Escala Real Y"
        ax.text(
            x_regua_y + tick_len_x * 7.0, (y_min + y_max) / 2, z_regua, nome_regua_y,
            fontsize=S["ax_label_size"], color=cor_nome, ha="center", va="top",
            fontweight=LABEL_WEIGHT, clip_on=False, zdir=(0, 1, 0), rotation_mode="anchor",
        )

        cax = fig.add_axes([0.91, 0.30, 0.02, 0.40])
        estilo_colorbar(fig.colorbar(surf, cax=cax), rotulo=label_z)
    else:
        estilo_colorbar(fig.colorbar(surf, ax=ax, shrink=0.55, aspect=8, pad=0.1), rotulo=label_z)

    return fig


# -------------------------------------------------------------------------
# B. GRÁFICO DE CONTORNO 2D (CONTOUR PLOT)
# -------------------------------------------------------------------------
def figura_contorno_2d():
    if usar_escala_real:
        fig = plt.figure(figsize=(13, 10), layout="constrained")
        fig.get_layout_engine().set(w_pad=0.35, h_pad=0.35)
    else:
        fig = plt.figure(figsize=(10, 8))
        fig.subplots_adjust(left=0.08, right=0.85, bottom=0.18, top=0.92)

    ax = fig.add_subplot(111)

    contour = ax.contourf(xi_grid, yi_grid, zi_grid, levels=contour_levels, cmap=cmap_mpl)

    contour_line_color = S["tr_cont_color"]
    cs = ax.contour(
        xi_grid, yi_grid, zi_grid,
        levels=max(contour_levels - 5, 5),
        colors=contour_line_color,
        linewidths=S["tr_cont_width"],
        linestyles=ESTILOS_LINHA[S["tr_cont_style"]],
    )
    if contour_labels:
        ax.clabel(
            cs,
            inline=True,
            fontsize=max(S["ax_tick_size"] - 1, 6),
            fmt="%.2f",
            colors=contour_line_color,
        )

    if df_pts is not None:
        ax.scatter(
            pts_x, pts_y, color=cor_pts, s=50 * (tam_pts / 6) ** 2, zorder=4,
            label=rotulo_pontos(), edgecolors="#ffffff", linewidths=0.8
        )
        ax.legend(
            fontsize=S["ax_tick_size"], labelcolor=S["ax_label_color"],
            facecolor=FUNDO, edgecolor=S["ax_tick_color"],
        )

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    ax.set_xlabel(label_x, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=8)
    ax.set_ylabel(label_y, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=8)

    ax.set_xticks(ticks_bonitos(x_min, x_max, TICKS_N))
    ax.set_yticks(ticks_bonitos(y_min, y_max, TICKS_N))

    ax.set_axisbelow(False)
    ax.grid(S["ax_grid_on"], color=S["ax_grid_color"], alpha=S["ax_grid_alpha"],
            linestyle=GRID_LS, linewidth=S["ax_grid_width"])
    estilo_ticks_2d(ax)
    if not S["ax_frame"]:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    if usar_escala_real:
        sec_x = ax.secondary_xaxis(-0.14, functions=(lambda v: cod_para_real(v, "x"), lambda r: real_para_cod(r, "x")))
        nome_regua_x = real_cfg["x"]["label"] or "Escala Real X"
        sec_x.set_xlabel(nome_regua_x, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=6)

        sec_y = ax.secondary_yaxis(-0.14, functions=(lambda v: cod_para_real(v, "y"), lambda r: real_para_cod(r, "y")))
        nome_regua_y = real_cfg["y"]["label"] or "Escala Real Y"
        sec_y.set_ylabel(nome_regua_y, fontsize=S["ax_label_size"], fontweight=LABEL_WEIGHT, color=S["ax_label_color"], labelpad=6)

        sec_x.set_xticks(np.linspace(real_cfg["x"]["min"], real_cfg["x"]["max"], TICKS_N or 5))
        sec_y.set_yticks(np.linspace(real_cfg["y"]["min"], real_cfg["y"]["max"], TICKS_N or 5))
        estilo_ticks_2d(sec_x, maiores_e_menores=False)
        estilo_ticks_2d(sec_y, maiores_e_menores=False)

    cb = fig.colorbar(contour, ax=ax, pad=0.03 if usar_escala_real else 0.05)
    estilo_colorbar(cb, rotulo=label_z)
    return fig


# -------------------------------------------------------------------------
# C. RENDERIZAÇÃO NO STREAMLIT
# -------------------------------------------------------------------------
with area_grafico:
    if graph_view == "Superfície 3D (RSM)":
        st.markdown(f"## Superfície de resposta 3D: {label_z}")
        with st.container(border=True), plt.rc_context(MPL_RC):
            fig = figura_superficie_3d()
            st.pyplot(fig)
            png = fig_para_png(fig, incluir_credito) if gerar_png else None
            plt.close(fig)
        botao_png(png, "superficie_3d")

    elif graph_view == "Contorno 2D (Contour)":
        st.markdown(f"## Gráfico de contorno 2D: {label_z}")
        with st.container(border=True), plt.rc_context(MPL_RC):
            fig = figura_contorno_2d()
            st.pyplot(fig)
            png = fig_para_png(fig, incluir_credito) if gerar_png else None
            plt.close(fig)
        botao_png(png, "contorno_2d")

    else:
        st.markdown(f"## Superfície de resposta 3D interativa: {label_z}")
        FONT_WEB = {
            "sans-serif": "Segoe UI, Helvetica Neue, Arial, sans-serif",
            "serif": "Georgia, Times New Roman, serif",
            "monospace": "Menlo, Consolas, monospace",
        }[S["ax_font"]]

        AXIS_HIGHLIGHT_COLOR = "#000000"
        AXIS_STYLE = {
            "label": S["ax_label_color"],
            "tick": S["ax_tick_color"],
            "line": S["ax_line_color"],
            "highlight": AXIS_HIGHLIGHT_COLOR,
            "width": float(S["ax_line_width"]) * 2,
        }

        def eixo_plotly(titulo):
            eixo = {
                "title": {
                    "text": f"<b>{html.escape(titulo)}</b>" if S["ax_label_bold"] else html.escape(titulo),
                    "font": {"size": S["ax_label_size"] + 2, "color": S["ax_label_color"], "family": FONT_WEB},
                },
                "tickfont": {"size": S["ax_tick_size"] + 1, "color": S["ax_tick_color"], "family": FONT_WEB},
                "color": S["ax_tick_color"],
                "showline": True,
                "linecolor": S["ax_line_color"],
                "linewidth": float(S["ax_line_width"]) * 2,
                "showgrid": bool(S["ax_grid_on"]),
                "gridcolor": hex_rgba(S["ax_grid_color"], S["ax_grid_alpha"]),
                "gridwidth": float(S["ax_grid_width"]) * 2,
                "zeroline": False,
                "showbackground": bool(S["ax_pane_on"]),
                "backgroundcolor": S["ax_pane_color"],
                "ticks": "inside" if TICK_DIR == "in" else "outside",
                "ticklen": float(S["ax_tick_len"]),
                "tickcolor": S["ax_line_color"],
            }
            if DECIMAIS is not None:
                eixo["tickformat"] = f".{DECIMAIS}f"
            if TICKS_N:
                eixo["nticks"] = TICKS_N
            return eixo

        surface_trace = {
            "type": "surface",
            "x": xi.tolist(),
            "y": yi.tolist(),
            "z": np.asarray(zi_grid).tolist(),
            "colorscale": CMAP_TO_PLOTLY.get(cmap_choice, "Viridis"),
            "reversescale": bool(paleta_invertida),
            "opacity": 0.92,
            "lighting": {"ambient": 0.78, "diffuse": 0.7, "specular": 0.12, "roughness": 0.7, "fresnel": 0.1},
            "colorbar": {
                "thickness": 14, "len": 0.72,
                "title": {"text": label_z, "font": {"color": S["ax_label_color"], "size": S["ax_label_size"] + 1}},
                "tickfont": {"color": S["ax_tick_color"], "size": S["ax_tick_size"] + 1},
                "outlinecolor": S["ax_line_color"],
            },
            "contours": {"z": {"show": True, "usecolormap": True, "highlightcolor": "white", "project_z": True}},
            "hovertemplate": (
                f"{label_x}: %{{x:.3f}}<br>{label_y}: %{{y:.3f}}<br>{label_z}: %{{z:.3f}}<extra></extra>"
                if not usar_escala_real else
                f"{label_x}: %{{x:.3f}} (real: %{{customdata[0]:.4g}})<br>"
                f"{label_y}: %{{y:.3f}} (real: %{{customdata[1]:.4g}})<br>"
                f"{label_z}: %{{z:.3f}}<extra></extra>"
            ),
        }
        if usar_escala_real:
            # No trace "surface" do Plotly, o hover indexa customdata como [i_x][j_y]
            # (o inverso de z, que é z[linha_y][coluna_x]). Por isso a transposição (1, 0, 2).
            surface_trace["customdata"] = np.stack(
                [cod_para_real(xi_grid, "x"), cod_para_real(yi_grid, "y")], axis=-1
            ).transpose(1, 0, 2).tolist()

        data_traces = [surface_trace]
        if df_pts is not None:
            pts_trace = {
                "type": "scatter3d",
                "x": np.asarray(pts_x).tolist(),
                "y": np.asarray(pts_y).tolist(),
                "z": np.asarray(pts_z).tolist(),
                "mode": "markers",
                "marker": {"size": int(tam_pts), "color": cor_pts, "line": {"color": "white", "width": 1}},
                "name": rotulo_pontos(para_plotly=True),
            }
            if pts_zmod is not None:
                pts_trace["customdata"] = np.stack([pts_zmod, pts_z - pts_zmod], axis=-1).tolist()
                pts_trace["hovertemplate"] = (
                    f"{label_x}: %{{x:.3f}}<br>{label_y}: %{{y:.3f}}<br>"
                    f"Observado: %{{z:.3f}}<br>Modelo: %{{customdata[0]:.3f}}<br>"
                    "Distância (obs − modelo): %{customdata[1]:.3f}<extra></extra>"
                )
            if mostrar_barras and pts_zmod is not None:
                bx, by, bz = [], [], []
                for _x, _y, _zo, _zm in zip(pts_x, pts_y, pts_z, pts_zmod):
                    if np.isfinite(_zo) and np.isfinite(_zm):
                        bx += [float(_x), float(_x), None]
                        by += [float(_y), float(_y), None]
                        bz += [float(_zo), float(_zm), None]
                data_traces.append({
                    "type": "scatter3d", "mode": "lines",
                    "x": bx, "y": by, "z": bz,
                    "line": {
                        "color": S["tr_bar_color"],
                        "width": max(1, int(round(S["tr_bar_width"] * 3.5))),
                        "dash": DASH_PLOTLY[S["tr_bar_style"]],
                    },
                    "name": "Distância ponto–superfície",
                    "hoverinfo": "skip",
                })
            data_traces.append(pts_trace)

        ex, ey, ez = eixo_plotly(label_x), eixo_plotly(label_y), eixo_plotly(label_z)
        ex["range"] = [float(x_min), float(x_max)]
        ey["range"] = [float(y_min), float(y_max)]

        layout = {
            "scene": {
                "xaxis": ex, "yaxis": ey, "zaxis": ez,
                "bgcolor": FUNDO,
                "camera": {"eye": {"x": 1.55, "y": -1.55, "z": 1.1}},
            },
            "paper_bgcolor": FUNDO,
            "font": {"family": FONT_WEB, "color": S["ax_label_color"]},
            "margin": {"l": 0, "r": 0, "t": 10, "b": 0},
            "annotations": ([{
                "xref": "paper", "yref": "paper", "x": 0.995, "y": 0.005,
                "xanchor": "right", "yanchor": "bottom", "showarrow": False,
                "text": CREDITO_CURTO, "font": {"size": 11, "color": "#8A8A8A"},
            }] if incluir_credito else []),
            "legend": {
                "x": 0.02, "y": 0.02, "xanchor": "left", "yanchor": "bottom",
                "font": {"color": S["ax_label_color"]},
                "bgcolor": hex_rgba(FUNDO, 0.85),
                "bordercolor": hex_rgba(S["ax_tick_color"], 0.35), "borderwidth": 1,
            },
        }

        if usar_escala_real:
            z_data_min = float(np.nanmin(zi_grid))
            z_data_max = float(np.nanmax(zi_grid))
            z_offset = (z_data_max - z_data_min) * 0.24 or 1.0
            tick_len = z_offset * 0.28
            z_ruler = z_data_min - z_offset

            REGUA_COR = S["ax_line_color"]
            REGUA_TXT = S["ax_tick_size"] + 2

            def linha_com_tracos(base_pts, tracos_pts):
                xs, ys, zs = [], [], []
                for seg in base_pts + tracos_pts:
                    for p in seg:
                        xs.append(p[0]); ys.append(p[1]); zs.append(p[2])
                    xs.append(None); ys.append(None); zs.append(None)
                return {
                    "type": "scatter3d", "mode": "lines", "x": xs, "y": ys, "z": zs,
                    "line": {"color": REGUA_COR, "width": max(2, int(round(S["ax_line_width"] * 3)))},
                    "hoverinfo": "skip", "showlegend": False,
                }

            def fmt_real(v):
                return f"{v:.{DECIMAIS}f}" if DECIMAIS is not None else f"{v:g}"

            tx_real = np.linspace(real_cfg["x"]["min"], real_cfg["x"]["max"], TICKS_N or 5)
            tx_cod = real_para_cod(tx_real, "x")
            mask_x = (tx_cod >= x_min - 1e-6) & (tx_cod <= x_max + 1e-6)
            seg_base_x = [[(float(x_min), float(y_min), z_ruler), (float(x_max), float(y_min), z_ruler)]]
            seg_tick_x = [[(float(cx), float(y_min), z_ruler - tick_len / 2), (float(cx), float(y_min), z_ruler + tick_len / 2)]
                          for cx in tx_cod[mask_x]]
            data_traces.append(linha_com_tracos(seg_base_x, seg_tick_x))
            data_traces.append({
                "type": "scatter3d",
                "x": tx_cod[mask_x].tolist(),
                "y": [float(y_min)] * int(mask_x.sum()),
                "z": [z_ruler - tick_len / 2] * int(mask_x.sum()),
                "mode": "text",
                "text": [fmt_real(v) for v in tx_real[mask_x]],
                "textposition": "bottom center",
                "textfont": {"size": REGUA_TXT, "color": S["ax_label_color"], "family": FONT_WEB},
                "hoverinfo": "skip",
                "showlegend": False,
                "name": real_cfg["x"]["label"] or "Escala Real X",
            })

            ty_real = np.linspace(real_cfg["y"]["min"], real_cfg["y"]["max"], TICKS_N or 5)
            ty_cod = real_para_cod(ty_real, "y")
            mask_y = (ty_cod >= y_min - 1e-6) & (ty_cod <= y_max + 1e-6)
            seg_base_y = [[(float(x_max), float(y_min), z_ruler), (float(x_max), float(y_max), z_ruler)]]
            seg_tick_y = [[(float(x_max), float(cy), z_ruler - tick_len / 2), (float(x_max), float(cy), z_ruler + tick_len / 2)]
                          for cy in ty_cod[mask_y]]
            data_traces.append(linha_com_tracos(seg_base_y, seg_tick_y))
            data_traces.append({
                "type": "scatter3d",
                "x": [float(x_max)] * int(mask_y.sum()),
                "y": ty_cod[mask_y].tolist(),
                "z": [z_ruler - tick_len / 2] * int(mask_y.sum()),
                "mode": "text",
                "text": [fmt_real(v) for v in ty_real[mask_y]],
                "textposition": "bottom center",
                "textfont": {"size": REGUA_TXT, "color": S["ax_label_color"], "family": FONT_WEB},
                "hoverinfo": "skip",
                "showlegend": False,
                "name": real_cfg["y"]["label"] or "Escala Real Y",
            })

            layout["scene"]["zaxis"]["range"] = [z_ruler - tick_len * 3.0, z_data_max]

        _plotly_js = carregar_plotly_js()
        if _plotly_js:
            plotly_tag = f"<script>{_plotly_js}</script>"
        else:
            plotly_tag = '<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>'
            st.warning(
                "Plotly.js local não encontrado: o gráfico interativo precisa de internet. "
                "Coloque o arquivo plotly.min.js na pasta assets/ ao lado do app."
            )

        chip_bg = hex_rgba(FUNDO, 0.95)
        chip_borda = hex_rgba(S["ax_tick_color"], 0.6)

        def chip(chip_id, letra, texto, topo):
            return (
                f'<div id="{chip_id}" class="axis-chip" style="top:{topo}px">'
                f'<span class="axis-letter">{letra}</span>{html.escape(texto)}</div>'
            )

        html_code = f"""
        <div id="plot-wrapper" style="position:relative; width:100%; height:100vh;">
            <div id="plotdiv" style="width:100%; height:100vh;"></div>
            {chip("chip-x", "X", label_x, 10)}
            {chip("chip-y", "Y", label_y, 46)}
            {chip("chip-z", "Z", label_z, 82)}
        </div>
        <style>
            html, body {{ height: 100%; margin: 0; background: {FUNDO}; }}
            .axis-chip {{
                position: absolute;
                left: 20px;
                max-width: 280px;
                background: {chip_bg};
                border: 1.5px solid {chip_borda};
                border-radius: 8px;
                padding: 5px 11px 5px 6px;
                font-size: 12.5px;
                font-family: {json.dumps(FONT_WEB)}, sans-serif;
                color: {S["ax_label_color"]};
                cursor: ns-resize;
                user-select: none;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                z-index: 20;
                box-shadow: 0 2px 6px rgba(0,0,0,0.12);
                transition: border-color 0.15s ease, box-shadow 0.15s ease;
            }}
            .axis-letter {{
                display: inline-block;
                min-width: 20px;
                margin-right: 8px;
                padding: 1px 5px;
                text-align: center;
                font-weight: 700;
                border-radius: 4px;
                background: #262626;
                color: #ffffff;
            }}
            .axis-chip.active {{
                border-color: #000000;
                box-shadow: 0 0 0 2px #00000033, 0 2px 8px rgba(0,0,0,0.2);
            }}
            .axis-chip.active .axis-letter {{
                background: #000000;
                color: #ffffff;
            }}
        </style>
        {plotly_tag}
        <script>
        var data = {js_json(data_traces)};
        var layout = {js_json(layout)};
        var config = {{displaylogo: false, scrollZoom: true, responsive: true, toImageButtonOptions: {{format: 'png', filename: 'superficie_rsm', scale: 3}}}};
        var gd = document.getElementById('plotdiv');
        var AXIS_STYLE = {js_json(AXIS_STYLE)};

        Plotly.newPlot(gd, data, layout, config).then(function() {{

            function paintAxis(axisLetter, mode) {{
                var c = (mode === 'hover')
                    ? {{label: AXIS_STYLE.highlight, tick: AXIS_STYLE.highlight, line: AXIS_STYLE.highlight}}
                    : AXIS_STYLE;
                var p = 'scene.' + axisLetter + 'axis.';
                var update = {{}};
                update[p + 'title.font.color'] = c.label;
                update[p + 'tickfont.color'] = c.tick;
                update[p + 'linecolor'] = c.line;
                update[p + 'linewidth'] = (mode === 'hover') ? AXIS_STYLE.width * 2.2 : AXIS_STYLE.width;
                Plotly.relayout(gd, update);
            }}

            function zoomAxis(axisLetter, factor) {{
                var scene = gd._fullLayout.scene;
                var range = scene[axisLetter + 'axis'].range.slice();
                var mid = (range[0] + range[1]) / 2;
                var half = ((range[1] - range[0]) / 2) * factor;
                if (Math.abs(half) < 1e-6) {{ half = 0.01; }}
                var update = {{}};
                update['scene.' + axisLetter + 'axis.range'] = [mid - half, mid + half];
                Plotly.relayout(gd, update);
            }}

            function setupChip(chipId, axisLetter) {{
                var chip = document.getElementById(chipId);

                chip.addEventListener('mouseenter', function() {{
                    chip.classList.add('active');
                    paintAxis(axisLetter, 'hover');
                }});

                chip.addEventListener('mouseleave', function() {{
                    chip.classList.remove('active');
                    paintAxis(axisLetter, 'rest');
                }});

                chip.addEventListener('wheel', function(e) {{
                    if (!e.ctrlKey) return;
                    e.preventDefault();
                    e.stopPropagation();
                    var factor = e.deltaY > 0 ? 1.12 : 0.89;
                    zoomAxis(axisLetter, factor);
                }}, {{passive: false}});
            }}

            setupChip('chip-x', 'x');
            setupChip('chip-y', 'y');
            setupChip('chip-z', 'z');
        }});
        </script>
        """

        with st.container(border=True):
            components.html(html_code, height=740)
        st.caption(
            "Arraste para girar. Role o mouse sobre a superfície para dar zoom geral. "
            "Segure **Ctrl** e role o mouse **em cima de uma das etiquetas** no canto superior "
            "esquerdo para esticar ou encolher só aquele eixo."
        )
