from dataclasses import asdict, dataclass
import json
import os
import urllib.parse
import zipfile
import requests
import pandas as pd

BASE_APP_URL = "https://pokedex-aeronaves-3xhqk2mj2r7spoepkaivkc.streamlit.app"

try:
  from IPython.display import Image, display
  NO_COLAB = True
except ImportError:
  NO_COLAB = False


@dataclass
class Aeronave:
  codigo_icao: str
  nome: str
  config_motor: str
  porte_wtc: str
  evolui_de: str | None = None
  descricao: str | None = None
  imagem_url: str | None = None
  velocidade_kmh: str | None = None
  alcance_km: str | None = None
  capturada: bool = False

  @property
  def url_direta(self) -> str:
    codigo = self.codigo_icao.strip().upper()
    return f"{BASE_APP_URL}/?icao={codigo}"

  @property
  def categoria(self) -> str:
    return "Geral / Aviação Civil"

  @property
  def tipo_operacional(self) -> str:
    icao = self.codigo_icao.upper()
    if "Helicóptero" in self.config_motor or icao.startswith(("H", "UH", "AH", "CH", "MI")):
      return "🚁 Helicóptero / Asa Rotativa"
    if icao.startswith(("F", "SU", "MIG", "SB39", "EUFI", "RFAL")):
      return "✈️ Caça (Fighter)"
    if icao.startswith(("B1", "B2", "B52", "TU95", "TU160")):
      return "💣 Bombardeiro (Bomber)"
    if icao.startswith(("A10", "A29", "AV8", "SU25")):
      return "🎯 Ataque ao Solo (Attack)"
    if icao.startswith(("C1", "C2", "C3", "C5", "E390", "A400", "AN12", "IL76")):
      return "📦 Transporte Tático/Logístico (Transport)"
    if icao.startswith(("E2", "E3", "E7", "P8", "KC", "RC")):
      return "📡 Vigilância / Reabastecimento / Guerra Eletrônica"
    if icao.startswith(("B7", "A3", "E19", "E29", "CRJ", "AT7", "DH8", "CONC")):
      return "🛫 Passageiros / Linha Aérea Comercial"
    return "🛩️ Aviação Geral / Utilitário"

  def exibir_cabecalho(self):
    status = "⭐ AVISTADA" if self.capturada else "⚪ Não avistada"
    print("=" * 60)
    print(f"✈️  [{self.codigo_icao}] {self.nome} ({status})")
    print(f"📂 Categoria: {self.categoria} | ⚖️ Porte: {self.porte_wtc}")
    print(f"🏷️  Classificação: {self.tipo_operacional}")
    print(f"⚙️  Motorização: {self.config_motor}")
    print(f"🔄 Evolui de: {self.evolui_de or '[Forma Base]'}")
    print(f"🚀 Velocidade Máx: {self.velocidade_kmh or 'Não catalogada'}")
    print(f"🌐 Alcance: {self.alcance_km or 'Não catalogado'}")

  def exibir_rodape(self):
    if self.descricao:
      print(f"\n📖 Wikipédia: {self.descricao}")
    if self.imagem_url:
      print(f"\n🖼️  Foto: {self.imagem_url}")
      if NO_COLAB:
        display(Image(url=self.imagem_url, width=450))
    else:
      print("\n⚠️ Nenhuma foto retornada pela Wikipédia.")
    print(f"🔗 URL direta: {self.url_direta}")
    print("=" * 60)

  def exibir_ficha(self):
    self.exibir_cabecalho()
    self.exibir_rodape()


@dataclass
class AeronaveComercial(Aeronave):
  capacidade_passageiros: str = "Não informada"

  @property
  def categoria(self) -> str:
    return "Comercial"

  def exibir_ficha(self):
    self.exibir_cabecalho()
    print(f"💺 Capacidade: {self.capacidade_passageiros}")
    self.exibir_rodape()


@dataclass
class AeronaveMilitar(Aeronave):
  funcao_tatica: str = "Multimissão"

  @property
  def categoria(self) -> str:
    return "Militar"

  def exibir_ficha(self):
    self.exibir_cabecalho()
    print(f"🎯 Função Tática: {self.funcao_tatica}")
    self.exibir_rodape()


FICHAS_BASE = {
    "B738": ("Boeing 737-800", "Comercial", "876 km/h", "5.436 km", "162 a 189 passageiros"),
    "B38M": ("Boeing 737 MAX 8", "Comercial", "839 km/h", "6.570 km", "178 a 210 passageiros"),
    "B77W": ("Boeing 777-300ER", "Comercial", "945 km/h", "13.649 km", "365 a 396 passageiros"),
    "A320": ("Airbus A320", "Comercial", "871 km/h", "6.150 km", "150 a 180 passageiros"),
    "A20N": ("Airbus A320neo", "Comercial", "871 km/h", "6.300 km", "165 a 194 passageiros"),
    "E195": ("Embraer E195", "Comercial", "870 km/h", "4.260 km", "118 a 124 passageiros"),
    "E295": ("Embraer E195-E2", "Comercial", "870 km/h", "4.815 km", "120 a 146 passageiros"),
    "E390": ("Embraer C-390 Millennium", "Militar", "988 km/h", "6.240 km", "Transporte Tático"),
    "A29": ("Embraer A-29 Super Tucano", "Militar", "590 km/h", "1.330 km", "Ataque Leve"),
    "F15": ("McDonnell Douglas F-15 Eagle", "Militar", "2.655 km/h", "3.900 km", "Superioridade Aérea"),
    "F16": ("General Dynamics F-16 Fighting Falcon", "Militar", "2.120 km/h", "4.220 km", "Caça Multifunção"),
    "F22": ("Lockheed Martin F-22 Raptor", "Militar", "2.414 km/h", "2.960 km", "Caça Furtivo (Stealth)"),
    "F35": ("Lockheed Martin F-35 Lightning II", "Militar", "1.930 km/h", "2.220 km", "Caça Furtivo Multifunção"),
    "SB39": ("Saab JAS 39 Gripen", "Militar", "2.460 km/h", "3.200 km", "Defesa Aérea"),
    "A10": ("Fairchild Republic A-10 Thunderbolt II", "Militar", "706 km/h", "4.150 km", "Apoio Aéreo Aproximado"),
}

EVOLUCOES = {
    "B738": "Boeing 737-100",
    "B38M": "Boeing 737-800",
    "B77W": "Boeing 777-200",
    "A20N": "Airbus A320",
    "E295": "Embraer E195",
    "F16": "YF-16 Prototype",
}


class PokedexAeronaves:

  def __init__(self, arquivo_zip="icao_aircraft_types.zip"):
    self.aeronaves: dict[str, Aeronave] = {}
    self.arquivo_zip = arquivo_zip
    self.cache_base = "icao_types_cache.json"
    self.cache_detalhes = "pokedex_detalhes.json"
    self.detalhes_salvos = self._ler_json(self.cache_detalhes)
    self.headers = {"User-Agent": "PokedexCOMP2/1.0 (https://google.com)"}

  def url_direta(self, codigo_icao: str) -> str:
    codigo = codigo_icao.strip().upper()
    return f"{BASE_APP_URL}/?icao={codigo}"

  def preencher_imagens_lote(self, codigos_icao: list[str], limite: int = 20):
    consultadas = 0
    for codigo in codigos_icao:
      if consultadas >= limite:
        break
      aero = self.aeronaves.get(codigo.strip().upper())
      if not aero or aero.imagem_url:
        continue
      self.consultar_wikipedia(aero)
      consultadas += 1

  def _ler_json(self, caminho: str) -> dict:
    if os.path.exists(caminho):
      with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)
    return {}

  def _salvar_json(self, caminho: str, dados: dict):
    with open(caminho, "w", encoding="utf-8") as f:
      json.dump(dados, f, ensure_ascii=False, indent=2)

  def _decodificar_motor(self, desc: str) -> str:
    if not desc or len(desc) < 3:
      return desc or "Desconhecido"
    tipos = {"L": "Avião Terrestre", "S": "Hidroavião", "A": "Anfíbio", "H": "Helicóptero"}
    motores = {"J": "Jato", "T": "Turboélice", "P": "Pistão", "E": "Elétrico"}
    it = iter(desc)
    c1, c2, c3 = next(it, ""), next(it, ""), next(it, "")
    return f"{tipos.get(c1, 'Aeronave')} ({c2}x {motores.get(c3, c3)})"

  def _decodificar_porte(self, wtc: str) -> str:
    return {"L": "Leve", "M": "Médio", "H": "Pesado", "J": "Super Pesado"}.get(wtc, "N/A")

  def carregar_catalogo(self):
    dados = self._ler_json(self.cache_base)

    if not dados and os.path.exists(self.arquivo_zip):
      with zipfile.ZipFile(self.arquivo_zip, "r") as z:
        nome_json = next(f for f in z.namelist() if f.endswith(".json"))
        with z.open(nome_json) as f:
          dados = json.load(f)

    if not dados:
      raise FileNotFoundError(f"Arquivo '{self.arquivo_zip}' não encontrado.")

    # LIMPEZA DOS DADOS COM PANDAS

    total_original = len(dados)

    # Transforma o dicionário em DataFrame
    df = pd.DataFrame.from_dict(dados, orient="index")
    df.index.name = "icao"
    df = df.reset_index()

    # Padroniza os códigos ICAO
    df["icao"] = df["icao"].astype("string").str.strip().str.upper()

    # Remove registros sem código ICAO
    df = df.dropna(subset=["icao"])
    df = df[df["icao"] != ""]

    # Remove registros duplicados
    df = df.drop_duplicates(subset=["icao"], keep="first")

    # Trata valores ausentes e padroniza os textos
    for coluna in ["desc", "wtc"]:
      if coluna in df.columns:
        df[coluna] = df[coluna].astype("string").str.strip().str.upper()
        df[coluna] = df[coluna].fillna("")

    # Converte novamente para dicionário
    df = df.astype(object).where(pd.notna(df), None)
    dados = df.set_index("icao").to_dict(orient="index")

    # Salva os dados tratados
    self._salvar_json(self.cache_base, dados)

    # Exibe o resultado da limpeza
    print("\n🧹 LIMPEZA DOS DADOS ICAO")
    print(f"Registros originais: {total_original}")
    print(f"Registros após limpeza: {len(dados)}")
    print(f"Registros removidos: {total_original - len(dados)}")

    # CRIAÇÃO DOS OBJETOS DA POKÉDEX

    for icao, info in dados.items():
      motor = self._decodificar_motor(info.get("desc", ""))
      porte = self._decodificar_porte(info.get("wtc", ""))
      evo = EVOLUCOES.get(icao)

      if icao in FICHAS_BASE:
        nome, cat, vel, alc, extra = FICHAS_BASE[icao]

        if cat == "Comercial":
          aero = AeronaveComercial(icao, nome, motor, porte, evo, None, None, vel, alc, False, extra)
        else:
          aero = AeronaveMilitar(icao, nome, motor, porte, evo, None, None, vel, alc, False, extra)
      else:
        aero = Aeronave(icao, f"Modelo ICAO {icao}", motor, porte, evo)

      if icao in self.detalhes_salvos:
        s = self.detalhes_salvos[icao]
        aero.capturada = s.get("capturada", False)
        aero.descricao = s.get("descricao")
        aero.imagem_url = s.get("imagem_url")

        if s.get("nome"):
          aero.nome = s["nome"]

      self.aeronaves[icao] = aero

    print(f"✅ Pokédex carregada com {len(self.aeronaves)} aeronaves!\n")

  def buscar_codigos(self, termo: str):
    t = termo.lower().replace("-", "")
    print(f"\n🔎 Resultados para '{termo}':")
    achados = [
        a for a in self.aeronaves.values()
        if t in a.nome.lower().replace("-", "") or t in a.codigo_icao.lower()
    ]
    for a in achados[:12]:
      print(f"{'⭐' if a.capturada else '  '} • [{a.codigo_icao}] {a.nome} ({a.tipo_operacional})")
    if not achados:
      print("  Nenhuma aeronave encontrada.")

  def listar_por_categoria(self, cat: str):
    print(f"\n📂 Categoria '{cat}':")
    achados = [a for a in self.aeronaves.values() if a.categoria.lower() == cat.lower()]
    for a in achados[:15]:
      print(f"{'⭐' if a.capturada else '  '} • [{a.codigo_icao}] {a.nome} — {a.tipo_operacional}")

  def consultar_wikipedia(self, aero: Aeronave):
    print(f"📡 Buscando '{aero.nome}' na Wikipédia...")
    consulta = f"ICAO {aero.codigo_icao} aircraft" if "ICAO" in aero.nome else aero.nome
    try:
      api_url = "".join(["https://", "en.wikipedia.org", "/w/api.php"])
      params = {"action": "query", "list": "search", "srsearch": consulta, "format": "json", "srlimit": 1}
      lista = requests.get(api_url, params=params, headers=self.headers, timeout=8).json().get("query", {}).get("search", [])
      if lista:
        titulo = urllib.parse.quote(next(iter(lista)).get("title", "").replace(" ", "_"))
        rest_url = "".join(["https://", "en.wikipedia.org", "/api/rest_v1/page/summary/", titulo])
        s = requests.get(rest_url, headers=self.headers, timeout=8).json()
        if "ICAO" in aero.nome:
          aero.nome = s.get("title", aero.nome)
        aero.descricao = s.get("extract")
        aero.imagem_url = (s.get("thumbnail") or {}).get("source") or (s.get("originalimage") or {}).get("source")
        dados_aero = asdict(aero)
        dados_aero["url_direta"] = aero.url_direta
        self.detalhes_salvos[aero.codigo_icao] = dados_aero
        self._salvar_json(self.cache_detalhes, self.detalhes_salvos)
        print("✅ Dados e foto carregados!")
    except Exception as e:
      print(f"⚠️ Erro na Wikipédia: {e}")

  def inspecionar_aeronave(self, icao: str):
    icao_limpo = icao.strip().upper()
    aero = self.aeronaves.get(icao_limpo)
    if not aero:
      print(f"🔎 Código '{icao_limpo}' fora da frota ativa. Buscando histórico na Wikipédia...")
      aero = Aeronave(icao_limpo, f"ICAO {icao_limpo} aircraft", "Histórico / Não especificado", "N/A")
      self.aeronaves[icao_limpo] = aero
    if not aero.descricao or not aero.imagem_url:
      self.consultar_wikipedia(aero)
    aero.exibir_ficha()

  def registrar_avistamento(self, icao: str):
    aero = self.aeronaves.get(icao.strip().upper())
    if not aero:
      print("❌ Código ICAO não encontrado. Inspecione o modelo na opção 3 primeiro.")
      return
    aero.capturada = True
    dados_aero = asdict(aero)
    dados_aero["url_direta"] = aero.url_direta
    self.detalhes_salvos[aero.codigo_icao] = dados_aero
    self._salvar_json(self.cache_detalhes, self.detalhes_salvos)
    print(f"🎉 Avistamento registrado! [{aero.codigo_icao}] {aero.nome} adicionado ao Meu Hangar!")

  def ver_meu_hangar(self):
    avistadas = [a for a in self.aeronaves.values() if a.capturada]
    print(f"\n🏢 MEU HANGAR — Aeronaves Avistadas ({len(avistadas)}/{len(self.aeronaves)}):")
    if not avistadas:
      print("  Seu hangar ainda está vazio. Use a opção 4 para registrar um avistamento!")
    for a in avistadas:
      print(f"  ⭐ [{a.codigo_icao}] {a.nome} — {a.tipo_operacional}")


def menu_interativo():
  p = PokedexAeronaves()
  p.carregar_catalogo()
  while True:
    print("\n--- ✈️ POKÉDEX DE AERONAVES ---")
    print("1. Buscar por nome ou código ICAO")
    print("2. Listar por categoria (Comercial / Militar)")
    print("3. Inspecionar ficha técnica + Foto Wikipédia")
    print("4. Registrar Avistamento")
    print("5. Meu Hangar")
    print("0. Sair")
    op = input("Opção: ").strip()
    if op == "1":
      p.buscar_codigos(input("Nome ou código: "))
    elif op == "2":
      p.listar_por_categoria(input("Comercial ou Militar: "))
    elif op == "3":
      p.inspecionar_aeronave(input("Código ICAO (ex: F15, CONC, B52, E195): "))
    elif op == "4":
      p.registrar_avistamento(input("Código ICAO avistado: "))
    elif op == "5":
      p.ver_meu_hangar()
    elif op == "0":
      print("Fechando Hangar em 3, 2, 1, TOP.")
      break
    else:
      print("Opção inválida!")
