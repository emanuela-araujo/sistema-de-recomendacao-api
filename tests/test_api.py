import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rest_api import app

client = TestClient(app)


# ── Testes: Content-Based ──────────────────────────────────────────────────────

def test_content_based_musica_existente():
    """Deve retornar recomendações para uma música válida."""
    response = client.get("/recommendations/content-based/Hey%2C%20Soul%20Sister")
    assert response.status_code == 200
    data = response.json()
    assert "recomendacoes" in data
    assert len(data["recomendacoes"]) > 0


def test_content_based_musica_inexistente():
    """Deve retornar 404 para uma música que não existe no dataset."""
    response = client.get("/recommendations/content-based/Musica%20Inexistente%20XYZ")
    assert response.status_code == 404


def test_content_based_limit():
    """O parâmetro limit deve controlar o número de resultados."""
    response = client.get("/recommendations/content-based/TiK%20ToK?limit=3")
    assert response.status_code == 200
    assert len(response.json()["recomendacoes"]) <= 3


# ── Testes: Gênero/Artista ─────────────────────────────────────────────────────

def test_genre_artist_por_genero():
    """Deve filtrar por gênero e retornar músicas ordenadas por popularidade."""
    response = client.post("/recommendations/genre-artist", json={"genre": "pop", "limit": 5})
    assert response.status_code == 200
    recomendacoes = response.json()["recomendacoes"]
    assert len(recomendacoes) > 0
    # Verifica ordenação decrescente de popularidade
    popularidades = [r["Popularity"] for r in recomendacoes]
    assert popularidades == sorted(popularidades, reverse=True)


def test_genre_artist_filtro_invalido():
    """Deve retornar 404 quando nenhuma música bate com os filtros."""
    response = client.post(
        "/recommendations/genre-artist",
        json={"genre": "genero_que_nao_existe_xyz", "limit": 5}
    )
    assert response.status_code == 404


# ── Testes: Colaborativo ───────────────────────────────────────────────────────

def test_collaborative_usuario_valido():
    """Deve retornar recomendações para um usuário existente."""
    response = client.get("/recommendations/collaborative/user1")
    assert response.status_code == 200
    assert "recomendacoes" in response.json()


def test_collaborative_usuario_invalido():
    """Deve retornar 404 para usuário não cadastrado."""
    response = client.get("/recommendations/collaborative/usuario_fantasma")
    assert response.status_code == 404


# ── Testes: Híbrido ────────────────────────────────────────────────────────────

def test_hybrid_valido():
    """Deve combinar content-based e colaborativo corretamente."""
    response = client.post("/recommendations/hybrid", json={
        "song_title": "Hey, Soul Sister",
        "user_id": "user1",
        "content_weight": 0.6,
        "collab_weight": 0.4,
        "limit": 5
    })
    assert response.status_code == 200
    data = response.json()
    assert "recomendacoes" in data
    assert len(data["recomendacoes"]) > 0


def test_hybrid_musica_invalida():
    """Deve retornar 404 se a música não existir."""
    response = client.post("/recommendations/hybrid", json={
        "song_title": "Título Inexistente",
        "user_id": "user1"
    })
    assert response.status_code == 404


# ── Testes: Populares ──────────────────────────────────────────────────────────

def test_popular_sem_filtro():
    """Deve retornar as músicas mais populares sem filtros."""
    response = client.get("/recommendations/popular?limit=5")
    assert response.status_code == 200
    recomendacoes = response.json()["recomendacoes"]
    assert len(recomendacoes) > 0
    # Verifica que estão ordenadas por popularidade
    popularidades = [r["Popularity"] for r in recomendacoes]
    assert popularidades == sorted(popularidades, reverse=True)


def test_popular_filtro_ano():
    """Deve aceitar filtro por ano."""
    response = client.get("/recommendations/popular?year=2010&limit=5")
    # Pode retornar 200 ou 404 dependendo do dataset, mas não deve dar erro 500
    assert response.status_code in [200, 404]