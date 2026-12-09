# Pokédex de Aeronaves — Aviation Dashboard

## Arquivos necessários

Mantenha estes arquivos na mesma pasta:

- `app.py` — interface Streamlit
- `pokedex_aeronaves.py` — módulo Python original da Pokédex
- `icao_aircraft_types.zip` — base de aeronaves da ICAO
- `requirements.txt` — dependências

## Instalação no Windows

Abra o terminal na pasta do projeto e execute:

```bash
py -m pip install -r requirements.txt
```

## Executar

```bash
py -m streamlit run app.py
```

O Streamlit abrirá a aplicação no navegador, normalmente em `http://localhost:8501`.

## Funcionalidades

- Dashboard com indicadores da coleção
- Catálogo com busca e filtros
- Fichas técnicas e consulta à Wikipédia
- Meu Hangar
- Mapa de avistamentos com coordenadas inseridas manualmente
- Árvore evolutiva baseada no dicionário `EVOLUCOES`
- Conquistas e medalhas

## Persistência

O módulo original continua salvando os detalhes e o status de captura em `pokedex_detalhes.json`.
As localizações do mapa são salvas separadamente em `avistamentos.json`.

Faça backup desses arquivos para preservar sua coleção.
