import json
from pathlib import Path

import pandas as pd
import streamlit as st

from pokedex_aeronaves import PokedexAeronaves, EVOLUCOES

# ---------------------------------------------------------
# CONFIGURAÇÃO
# ---------------------------------------------------------
st.set_page_config(
    page_title="Aviation Dashboard | Pokédex",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
ARQUIVO_AVISTAMENTOS = BASE_DIR / "avistamentos.json"

# ---------------------------------------------------------
# ESTILO VISUAL — AVIATION DASHBOARD
# ---------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}
.stApp {
    background:
      radial-gradient(circle at 85% 0%, rgba(28, 91, 112, .18), transparent 30%),
      #071522;
    color: #EAF2F7;
}
[data-testid="stSidebar"] {
    background: #0B1D2B;
    border-right: 1px solid rgba(126, 177, 197, .16);
}
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
h1, h2, h3 { color: #F1F7FA !important; letter-spacing: -.04em; }
p, label, .stMarkdown { color: #C2D1DA; }
.eyebrow {
    color: #55D6C2; font-family: 'DM Mono', monospace;
    font-size: .76rem; letter-spacing: .16em; text-transform: uppercase;
}
.hero {
    background: linear-gradient(115deg, #102B3D 0%, #0C2131 58%, #12394A 100%);
    border: 1px solid rgba(92, 196, 196, .22);
    border-radius: 20px; padding: 28px 32px; margin-bottom: 22px;
}
.hero-title { font-size: 2.25rem; font-weight: 800; color: #F4FAFC; margin: 5px 0; }
.hero-sub { color: #AFC4CF; margin: 0; }
.metric-card {
    background: linear-gradient(145deg, #10283A, #0D2030);
    border: 1px solid rgba(135, 177, 195, .18);
    border-radius: 16px; padding: 18px 20px; min-height: 112px;
}
.metric-label { color: #8FAAB8; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; }
.metric-value { color: #F2F8FA; font-size: 1.9rem; font-weight: 800; margin-top: 7px; }
.metric-note { color: #55D6C2; font-size: .78rem; margin-top: 2px; }
.aircraft-card {
    background: #0D2130; border: 1px solid rgba(137, 177, 194, .18);
    border-radius: 16px; padding: 15px; margin-bottom: 12px;
}
.code-tag {
    color: #55D6C2; font-family: 'DM Mono', monospace;
    font-size: .76rem; letter-spacing: .08em;
}
.muted { color: #91A9B6; font-size: .85rem; }
.section-line { border-top: 1px solid rgba(137,177,194,.16); margin: 20px 0; }
div.stButton > button {
    background: #55D6C2; color: #06202A; border: 0;
    border-radius: 10px; font-weight: 800; min-height: 2.6rem;
}
div.stButton > button:hover { background: #82E8D8; color: #06202A; border: 0; }
.stProgress > div > div > div > div { background: #55D6C2; }
[data-testid="stMetric"] {
    background: #10283A; border: 1px solid rgba(135,177,195,.18);
    padding: 14px 16px; border-radius: 14px;
}
[data-testid="stMetricLabel"] { color: #91A9B6; }
[data-testid="stMetricValue"] { color: #F2F8FA; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# DADOS E FUNÇÕES AUXILIARES
# ---------------------------------------------------------
@st.cache_resource
def carregar_pokedex():
    pokedex = PokedexAeronaves()
    pokedex.carregar_catalogo()
    return pokedex

def ler_avistamentos():
    if ARQUIVO_AVISTAMENTOS.exists():
        try:
            return json.loads(ARQUIVO_AVISTAMENTOS.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}

def salvar_avistamentos(dados):
    ARQUIVO_AVISTAMENTOS.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def metric_card(label, value, note=""):
    st.markdown(
        f"""<div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
        </div>""",
        unsafe_allow_html=True,
    )

def registrar_captura(pokedex, codigo):
    pokedex.registrar_avistamento(codigo)
    st.toast(f"Avistamento de {codigo} registrado!", icon="✈️")

def nome_seguro(texto):
    # Protege aspas em rótulos do Graphviz.
    return str(texto).replace("\\", "\\\\").replace('"', '\\"')

# ---------------------------------------------------------
# ESTADO DA APLICAÇÃO
# ---------------------------------------------------------
if "pokedex" not in st.session_state:
    try:
        st.session_state.pokedex = carregar_pokedex()
    except FileNotFoundError as erro:
        st.error(
            f"{erro}\n\nColoque o arquivo icao_aircraft_types.zip "
            "na mesma pasta de app.py e pokedex_aeronaves.py."
        )
        st.stop()

if "avistamentos" not in st.session_state:
    st.session_state.avistamentos = ler_avistamentos()

p = st.session_state.pokedex
avistamentos = st.session_state.avistamentos
aeronaves = list(p.aeronaves.values())
capturadas = [a for a in aeronaves if a.capturada]
total = len(aeronaves)
total_capturadas = len(capturadas)
progresso = total_capturadas / total if total else 0

# ---------------------------------------------------------
# MENU LATERAL
# ---------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="eyebrow">AVIATION SYSTEMS</div>', unsafe_allow_html=True)
    st.markdown("## ✈️ AIRCRAFT<br>**POKÉDEX**", unsafe_allow_html=True)
    st.caption("Catálogo pessoal de avistamentos")
    st.markdown("---")
    pagina = st.radio(
        "NAVEGAÇÃO",
        ["Dashboard", "Catálogo", "Meu Hangar", "Mapa de avistamentos",
         "Árvore evolutiva", "Conquistas"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown(
        f"<div class='muted'>COLEÇÃO<br><b style='color:#55D6C2;font-size:1.3rem'>"
        f"{total_capturadas}/{total}</b> aeronaves avistadas</div>",
        unsafe_allow_html=True,
    )
    st.progress(progresso)
    st.caption("Dados locais • versão pessoal")

# ---------------------------------------------------------
# CABEÇALHO
# ---------------------------------------------------------
st.markdown(
    f"""<div class="hero">
    <div class="eyebrow">AIRCRAFT DATABASE / {pagina.upper()}</div>
    <div class="hero-title">{"Aviation Dashboard" if pagina == "Dashboard" else pagina}</div>
    <p class="hero-sub">Explore modelos, acompanhe seus avistamentos e construa sua coleção.</p>
    </div>""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------
if pagina == "Dashboard":
    st.markdown("### Visão geral da frota")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Modelos catalogados", f"{total:,}".replace(",", "."),
                    "Base de dados ICAO")
    with c2:
        metric_card("Avistadas", f"{total_capturadas}",
                    "Registradas no seu hangar")
    with c3:
        metric_card("Progresso", f"{progresso*100:.1f}%",
                    "Da coleção completa")
    with c4:
        metric_card("Comerciais / militares",
                    f"{sum(a.categoria == 'Comercial' for a in aeronaves)} / "
                    f"{sum(a.categoria == 'Militar' for a in aeronaves)}",
                    "Modelos classificados")

    st.markdown("### Progresso da coleção")
    st.progress(progresso)
    st.caption(f"{total_capturadas} de {total} aeronaves registradas.")

    esquerda, direita = st.columns([1.2, 1])
    with esquerda:
        st.markdown("#### Avistamentos recentes")
        recentes = [
            (codigo, dados) for codigo, dados in avistamentos.items()
            if codigo in p.aeronaves
        ]
        recentes.sort(key=lambda item: item[1].get("data", ""), reverse=True)
        if recentes:
            for codigo, dados in recentes[:5]:
                aero = p.aeronaves[codigo]
                st.markdown(
                    f"**✈️ {aero.nome}**  \n"
                    f"<span class='code-tag'>{codigo}</span> "
                    f"<span class='muted'>• {dados.get('data', 'Data não informada')}</span>",
                    unsafe_allow_html=True,
                )
        elif capturadas:
            for aero in capturadas[:5]:
                st.write(f"⭐ {aero.nome} · {aero.codigo_icao}")
        else:
            st.info("Seu primeiro avistamento ainda está esperando por você.")
    with direita:
        st.markdown("#### Distribuição por categoria")
        comercial = sum(a.categoria == "Comercial" for a in aeronaves)
        militar = sum(a.categoria == "Militar" for a in aeronaves)
        geral = total - comercial - militar
        st.write(f"**Comercial** · {comercial}")
        st.progress(comercial / total if total else 0)
        st.write(f"**Militar** · {militar}")
        st.progress(militar / total if total else 0)
        st.write(f"**Aviação geral** · {geral}")
        st.progress(geral / total if total else 0)

# ---------------------------------------------------------
# CATÁLOGO
# ---------------------------------------------------------
elif pagina == "Catálogo":
    st.markdown("### Explore a base de aeronaves")
    filtro1, filtro2, filtro3 = st.columns([2, 1, 1])
    with filtro1:
        termo = st.text_input("Pesquisar modelo ou código ICAO", placeholder="Ex.: Boeing 737, A320, F16")
    with filtro2:
        categoria = st.selectbox("Categoria", ["Todas", "Comercial", "Militar", "Geral"])
    with filtro3:
        status = st.selectbox("Status", ["Todos", "Avistadas", "Não avistadas"])

    resultados = aeronaves
    if termo:
        termo_limpo = termo.lower().replace("-", "")
        resultados = [
            a for a in resultados
            if termo_limpo in a.nome.lower().replace("-", "")
            or termo_limpo in a.codigo_icao.lower()
        ]
    if categoria != "Todas":
        resultados = [a for a in resultados if
                      (a.categoria if a.categoria in ("Comercial", "Militar") else "Geral") == categoria]
    if status == "Avistadas":
        resultados = [a for a in resultados if a.capturada]
    elif status == "Não avistadas":
        resultados = [a for a in resultados if not a.capturada]

    st.caption(f"{len(resultados)} resultado(s)")
    if not resultados:
        st.info("Nenhuma aeronave corresponde aos filtros.")
    else:
        for inicio in range(0, min(len(resultados), 90), 3):
            colunas = st.columns(3)
            for coluna, aero in zip(colunas, resultados[inicio:inicio + 3]):
                with coluna:
                    with st.container(border=True):
                        if aero.imagem_url:
                            st.image(aero.imagem_url, use_container_width=True)
                        else:
                            st.markdown(
                                "<div style='background:#102B3D;border-radius:10px;padding:35px;text-align:center;font-size:2.4rem'>✈️</div>",
                                unsafe_allow_html=True,
                            )
                        st.markdown(f"<span class='code-tag'>{aero.codigo_icao}</span>",
                                    unsafe_allow_html=True)
                        st.markdown(f"### {aero.nome}")
                        st.caption(aero.tipo_operacional)
                        st.write(f"**Porte:** {aero.porte_wtc}")
                        st.write(f"**Velocidade:** {aero.velocidade_kmh or 'Não catalogada'}")
                        with st.expander("Ficha técnica e informações"):
                            st.write(f"**Motorização:** {aero.config_motor}")
                            st.write(f"**Alcance:** {aero.alcance_km or 'Não catalogado'}")
                            st.write(f"**Evolui de:** {aero.evolui_de or 'Não informado'}")
                            if aero.descricao:
                                st.write(aero.descricao)
                            if aero.imagem_url:
                                st.markdown(f"[Abrir imagem original]({aero.imagem_url})")
                            if st.button("Consultar Wikipédia", key=f"wiki_{aero.codigo_icao}"):
                                with st.spinner("Consultando a Wikipédia..."):
                                    p.consultar_wikipedia(aero)
                                st.rerun()
                        if aero.capturada:
                            st.success("⭐ AVISTADA")
                        elif st.button("Registrar avistamento", key=f"avistar_{aero.codigo_icao}"):
                            registrar_captura(p, aero.codigo_icao)
                            st.rerun()

        if len(resultados) > 90:
            st.info("Exibindo os primeiros 90 resultados. Refine a pesquisa para encontrar outros modelos.")

# ---------------------------------------------------------
# MEU HANGAR
# ---------------------------------------------------------
elif pagina == "Meu Hangar":
    st.markdown("### Sua coleção pessoal")
    st.write(f"**{total_capturadas} aeronaves** registradas de {total} disponíveis.")
    st.progress(progresso)
    if not capturadas:
        st.info("Seu hangar está vazio. Vá ao Catálogo para registrar seu primeiro avistamento.")
    else:
        for inicio in range(0, len(capturadas), 3):
            cols = st.columns(3)
            for col, aero in zip(cols, capturadas[inicio:inicio + 3]):
                with col:
                    with st.container(border=True):
                        if aero.imagem_url:
                            st.image(aero.imagem_url, use_container_width=True)
                        st.markdown(f"<span class='code-tag'>{aero.codigo_icao}</span>",
                                    unsafe_allow_html=True)
                        st.markdown(f"### {aero.nome}")
                        st.caption(aero.tipo_operacional)
                        registro = avistamentos.get(aero.codigo_icao, {})
                        if registro.get("local"):
                            st.caption(f"📍 {registro['local']}")
                        if registro.get("data"):
                            st.caption(f"📅 {registro['data']}")

# ---------------------------------------------------------
# MAPA DE AVISTAMENTOS
# ---------------------------------------------------------
elif pagina == "Mapa de avistamentos":
    st.markdown("### Onde você encontrou suas aeronaves?")
    st.write("Registre uma localização para cada avistamento. As coordenadas são salvas localmente.")
    codigos_capturados = [a.codigo_icao for a in capturadas]
    if not codigos_capturados:
        st.info("Registre uma aeronave no Catálogo antes de adicionar um ponto ao mapa.")
    else:
        with st.form("form_localizacao"):
            codigo = st.selectbox(
                "Aeronave avistada",
                codigos_capturados,
                format_func=lambda x: f"{x} — {p.aeronaves[x].nome}",
            )
            local = st.text_input("Local (opcional)", placeholder="Ex.: Aeroporto Santos Dumont")
            lat_col, lon_col = st.columns(2)
            with lat_col:
                latitude = st.number_input("Latitude", min_value=-90.0, max_value=90.0,
                                            value=0.0, format="%.6f")
            with lon_col:
                longitude = st.number_input("Longitude", min_value=-180.0, max_value=180.0,
                                             value=0.0, format="%.6f")
            salvar_local = st.form_submit_button("Salvar localização")
            if salvar_local:
                if latitude == 0 and longitude == 0:
                    st.error("Informe coordenadas válidas diferentes de 0, 0.")
                else:
                    avistamentos[codigo] = {
                        **avistamentos.get(codigo, {}),
                        "latitude": latitude,
                        "longitude": longitude,
                        "local": local.strip(),
                        "data": avistamentos.get(codigo, {}).get("data", ""),
                    }
                    salvar_avistamentos(avistamentos)
                    st.session_state.avistamentos = avistamentos
                    st.success("Localização adicionada ao mapa!")
                    st.rerun()

    pontos = []
    for codigo, dados in avistamentos.items():
        if "latitude" in dados and "longitude" in dados:
            pontos.append({
                "latitude": dados["latitude"],
                "longitude": dados["longitude"],
                "Aeronave": p.aeronaves[codigo].nome if codigo in p.aeronaves else codigo,
                "ICAO": codigo,
                "Local": dados.get("local", ""),
            })
    st.markdown("#### Mapa da coleção")
    if pontos:
        st.map(pd.DataFrame(pontos), latitude="latitude", longitude="longitude", size=100)
        st.dataframe(pd.DataFrame(pontos)[["Aeronave", "ICAO", "Local", "latitude", "longitude"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("Ainda não há localizações salvas. Adicione latitude e longitude para visualizar seus avistamentos no mapa.")

# ---------------------------------------------------------
# ÁRVORE EVOLUTIVA
# ---------------------------------------------------------
elif pagina == "Árvore evolutiva":
    st.markdown("### Linhagens e evolução dos modelos")
    st.write("A árvore utiliza as relações cadastradas no dicionário EVOLUCOES do projeto.")
    relacoes = [(codigo, origem) for codigo, origem in EVOLUCOES.items()
                if codigo in p.aeronaves]
    if relacoes:
        linhas = ["digraph aeronaves {",
                  'graph [bgcolor="transparent", rankdir="LR", pad="0.3", nodesep="0.45", ranksep="0.8"];',
                  'node [shape="box", style="rounded,filled", fillcolor="#12364A", color="#55D6C2", fontcolor="#F1F7FA", fontname="Arial", margin="0.18,0.12"];',
                  'edge [color="#55D6C2", penwidth="1.5", arrowsize="0.8"];']
        for codigo, origem in relacoes:
            destino = p.aeronaves[codigo].nome
            linhas.append(f'"{nome_seguro(origem)}" -> "{nome_seguro(destino)}";')
        linhas.append("}")
        st.graphviz_chart("\n".join(linhas), use_container_width=True)
        st.markdown("#### Relações cadastradas")
        for codigo, origem in relacoes:
            aero = p.aeronaves[codigo]
            st.markdown(f"**{origem}** → **{aero.nome}** (`{codigo}`)")
    else:
        st.info("Nenhuma relação evolutiva cadastrada. Adicione relações ao dicionário EVOLUCOES em pokedex_aeronaves.py.")
    st.caption("Observação: as relações atuais são uma curadoria inicial do projeto, não uma classificação oficial da ICAO.")

# ---------------------------------------------------------
# CONQUISTAS
# ---------------------------------------------------------
elif pagina == "Conquistas":
    st.markdown("### Medalhas do seu hangar")
    st.write("As medalhas são desbloqueadas automaticamente conforme sua coleção cresce.")
    comerciais = sum(a.categoria == "Comercial" and a.capturada for a in aeronaves)
    militares = sum(a.categoria == "Militar" and a.capturada for a in aeronaves)
    helicopteros = sum("Helicóptero" in a.tipo_operacional and a.capturada for a in aeronaves)
    marcos = [
        ("Primeiro contato", "Registre sua primeira aeronave.", total_capturadas >= 1, "🛩️"),
        ("Colecionador iniciante", "Avistou 5 aeronaves.", total_capturadas >= 5, "🥉"),
        ("Spotter dedicado", "Avistou 10 aeronaves.", total_capturadas >= 10, "🥈"),
        ("Especialista", "Avistou 25 aeronaves.", total_capturadas >= 25, "🥇"),
        ("Lenda da aviação", "Avistou 50 aeronaves.", total_capturadas >= 50, "🏆"),
        ("Observador comercial", "Avistou 5 aeronaves comerciais.", comerciais >= 5, "🛫"),
        ("Defesa aérea", "Avistou 5 aeronaves militares.", militares >= 5, "🎖️"),
        ("Asa rotativa", "Avistou um helicóptero.", helicopteros >= 1, "🚁"),
        ("Hangar completo", "Avistou todos os modelos catalogados.", total > 0 and total_capturadas == total, "🌟"),
    ]
    desbloqueadas = sum(item[2] for item in marcos)
    a, b = st.columns(2)
    with a:
        metric_card("Medalhas desbloqueadas", f"{desbloqueadas}/{len(marcos)}",
                    "Continue explorando")
    with b:
        metric_card("Aeronaves avistadas", str(total_capturadas),
                    f"{progresso*100:.1f}% da coleção")
    st.progress(desbloqueadas / len(marcos))
    st.markdown("#### Quadro de medalhas")
    for nome, descricao, desbloqueada, emoji in marcos:
        with st.container(border=True):
            c1, c2 = st.columns([0.7, 4])
            with c1:
                st.markdown(f"<div style='font-size:2rem;text-align:center'>{emoji if desbloqueada else '🔒'}</div>",
                            unsafe_allow_html=True)
            with c2:
                st.markdown(f"**{nome}** {'· DESBLOQUEADA' if desbloqueada else '· BLOQUEADA'}")
                st.caption(descricao)

st.markdown(
    "<div class='section-line'></div><div class='muted' style='text-align:center'>"
    "AVIATION DASHBOARD · Pokédex de Aeronaves · Dados e avistamentos armazenados localmente"
    "</div>",
    unsafe_allow_html=True,
)
