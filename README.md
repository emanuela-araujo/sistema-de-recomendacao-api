<h1 align="center">API de Recomendação Musical Inteligente</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas" />
  <img src="https://img.shields.io/badge/scikit_learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="Scikit-Learn" />
</p>

## Sobre o Projeto
Este projeto é uma **API RESTful** desenvolvida para demonstrar a aplicabilidade de sistemas inteligentes em produção. O sistema fornece recomendações de músicas analisando um dataset real do Spotify, cruzando características acústicas com interações simuladas de usuários.

O objetivo principal foi construir uma arquitetura limpa e bem documentada, capaz de servir modelos de similaridade vetorial por meio de endpoints.

## Motores de Recomendação Implementados
O sistema resolve o problema de recomendação através de 5 abordagens distintas:

1. **Content-Based (Baseado em Conteúdo):** Utiliza **Similaridade de Cosseno** para sugerir faixas matematicamente próximas com base em `features` de áudio (BPM, Energia, Danceabilidade, etc).
2. **Filtro Colaborativo:** Mapeia padrões de comportamento e interações (likes, saves, plays) para conectar perfis de usuários semelhantes.
3. **Recomendação Híbrida:** Uma abordagem balanceada que combina scores baseados em conteúdo e scores colaborativos utilizando pesos customizáveis.
4. **Filtro de Metadados:** Buscas específicas por gênero musical e artista, com ordenação por popularidade.
5. **Trending/Populares:** Descoberta de tendências filtradas por recortes temporais (ano) ou nichos (gênero).