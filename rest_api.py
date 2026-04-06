from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from typing import Optional, Dict, List
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
import numpy as np


app = FastAPI(title="Sistema de Recomendação Musical")

# Base de dados
df = pd.read_csv('/Users/manu/Documents/Avaliacao1-DSIA/base-de-dados-spotify.csv', encoding='ISO-8859-1')
df.columns = [col.split('-')[0].strip() for col in df.columns]

features = ['Beats.Per.Minute', 'Energy', 'Danceability', 'Loudness/dB', 
            'Liveness', 'Valence', 'Length', 'Acousticness', 'Speechiness', 'Popularity']

if not df.empty:
    scaler = MinMaxScaler()
    df_normalized = df.copy()

    df_normalized[features] = df_normalized[features].fillna(0)
    df_normalized[features] = scaler.fit_transform(df_normalized[features])

    # Similaridade de cosseno
    similarity_matrix = cosine_similarity(df_normalized[features])

# Dados de usuários fictícios
user_interactions = {
    "user1": {
        "listened": ["Hey, Soul Sister", "Love The Way You Lie", "TiK ToK"],
        "liked": ["Hey, Soul Sister", "TiK ToK"],
        "saved": ["Hey, Soul Sister"]
    },
    "user2": {
        "listened": ["Hey, Soul Sister", "Bad Romance", "Just the Way You Are"],
        "liked": ["Bad Romance", "Just the Way You Are"],
        "saved": ["Just the Way You Are"]
    },
    "user3": {
        "listened": ["Love The Way You Lie", "Bad Romance", "Just the Way You Are"],
        "liked": ["Love The Way You Lie", "Bad Romance"],
        "saved": ["Bad Romance"]
    }
}


class GenreArtistRequest(BaseModel):
    genre: Optional[str] = None
    artist: Optional[str] = None
    limit: int = 5

class HybridRequest(BaseModel):
    song_title: str
    user_id: str
    content_weight: float = 0.7
    collab_weight: float = 0.3
    limit: int = 5

# Endpoints

# API 1: Recomendação Baseada em Conteúdo
@app.get(
    "/recommendations/content-based/{song_title}",
    responses={
        200: {
            "description": "Recomendações encontradas com sucesso",
            "content": {
                "application/json": {
                    "example": {
                        "recomendacoes": [
                            {
                                "title": "Just the Way You Are",
                                "artist": "Bruno Mars",
                                "the genre of the track": "pop",
                                "Popularity": 78
                            },
                            {
                                "title": "TiK ToK",
                                "artist": "Kesha",
                                "the genre of the track": "dance pop",
                                "Popularity": 80
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def content_based_recommendations(
    song_title: str, 
    limit: int = 5, 
    weights: Optional[Dict[str, float]] = None
):
    """Retorna músicas similares com base nas características musicais"""
    if df.empty or song_title not in df['title'].values:
        raise HTTPException(status_code=404, detail="Música não encontrada na base de dados")
    
    song_idx = df.index[df['title'] == song_title].tolist()[0]
    similarity_scores = list(enumerate(similarity_matrix[song_idx]))
    
    similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
    similar_indices = [i[0] for i in similarity_scores if i[0] != song_idx][:limit]
    
    recomendacoes = df.iloc[similar_indices][['title', 'artist', 'the genre of the track', 'Popularity']].to_dict(orient="records")
    return {"recomendacoes": recomendacoes}

# API 2: Recomendação Baseada em Gênero/Artista
@app.post("/recommendations/genre-artist")
async def genre_artist_recommendations(request: GenreArtistRequest):
    """Retorna músicas do mesmo gênero ou artista, ordenadas por popularidade"""
    filtered_df = df.copy()
    
    if request.genre:
        filtered_df = filtered_df[filtered_df['the genre of the track'].str.lower() == request.genre.lower()]
    if request.artist:
        filtered_df = filtered_df[filtered_df['artist'].str.lower() == request.artist.lower()]
        
    # Ordenação por popularidade
    filtered_df = filtered_df.sort_values(by='Popularity', ascending=False).head(request.limit)
    
    if filtered_df.empty:
        raise HTTPException(status_code=404, detail="Nenhuma música encontrada com os filtros especificados")
        
    return {"recomendacoes": filtered_df[['title', 'artist', 'the genre of the track', 'Popularity']].to_dict(orient="records")}

# API 3: Filtro Colaborativo
@app.get("/recommendations/collaborative/{user_id}")
async def collaborative_recommendations(user_id: str, limit: int = 5):
    """Sistema de recomendação baseado nas músicas curtidas/salvas com pesos cumulativos"""
    if user_id not in user_interactions:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    user_prefs = user_interactions[user_id]
    
    # Histórico completo do usuário alvo
    user_all_history = set(user_prefs.get("listened", []) + user_prefs.get("liked", []) + user_prefs.get("saved", []))
    
    # Considera como base de similaridade as curtidas e salvas
    user_strong_interests = set(user_prefs.get("liked", []) + user_prefs.get("saved", []))
    
    co_occurrences = {}
    
    for other_user, prefs in user_interactions.items():
        if other_user != user_id:
            other_strong_interests = set(prefs.get("liked", []) + prefs.get("saved", []))
            
            # Verifica se os usuários têm gostos relevantes em comum
            if user_strong_interests.intersection(other_strong_interests):
                # Avalia todas as músicas do usuário similar
                other_all_history = set(prefs.get("listened", []) + prefs.get("liked", []) + prefs.get("saved", []))
                
                for song in other_all_history:
                    if song not in user_all_history:
                        # Pesos cumulativos
                        weight = 0.0
                        if song in prefs.get("listened", []): weight += 0.5
                        if song in prefs.get("liked", []): weight += 1.0
                        if song in prefs.get("saved", []): weight += 1.5
                        
                        co_occurrences[song] = co_occurrences.get(song, 0) + weight
                        
    # Ordena as músicas pelos pontos acumulados
    sorted_recommendations = sorted(co_occurrences.items(), key=lambda x: x[1], reverse=True)[:limit]
    recommended_titles = [song[0] for song in sorted_recommendations]
    
    resultado = df[df['title'].isin(recommended_titles)][['title', 'artist', 'the genre of the track', 'Popularity']].to_dict(orient="records")
    return {"recomendacoes": resultado}

# API 4: Recomendação Híbrida
@app.post("/recommendations/hybrid")
async def hybrid_recommendations(request: HybridRequest):
    """Combina abordagens baseadas em conteúdo e filtro colaborativo com pesos cumulativos"""
    
    if df.empty or request.song_title not in df['title'].values:
        raise HTTPException(status_code=404, detail="Música não encontrada")
    
    # 1. Obter scores baseados em conteúdo
    song_idx = df.index[df['title'] == request.song_title].tolist()[0]
    content_scores = {df.iloc[i]['title']: score for i, score in enumerate(similarity_matrix[song_idx]) if i != song_idx}
    
    # 2. Obter scores colaborativos cumulativos
    collab_scores = {}
    if request.user_id in user_interactions:
        user_prefs = user_interactions[request.user_id]
        user_strong_interests = set(user_prefs.get("liked", []) + user_prefs.get("saved", []))
        user_all_history = set(user_prefs.get("listened", []) + user_prefs.get("liked", []) + user_prefs.get("saved", []))
        
        for other_user, prefs in user_interactions.items():
            if other_user != request.user_id:
                other_strong_interests = set(prefs.get("liked", []) + prefs.get("saved", []))
                
                if user_strong_interests.intersection(other_strong_interests):
                    other_all_history = set(prefs.get("listened", []) + prefs.get("liked", []) + prefs.get("saved", []))
                    
                    for song in other_all_history:
                        if song not in user_all_history:
                            # Aplica a soma de pesos
                            weight = 0.0
                            if song in prefs.get("listened", []): weight += 0.5
                            if song in prefs.get("liked", []): weight += 1.0
                            if song in prefs.get("saved", []): weight += 1.5
                            
                            collab_scores[song] = collab_scores.get(song, 0) + weight 
    
    # 3. Combinar os scores
    hybrid_scores = {}
    for title in df['title'].values:
        if title != request.song_title:
            c_score = content_scores.get(title, 0) * request.content_weight
            col_score = collab_scores.get(title, 0) * request.collab_weight
            hybrid_scores[title] = c_score + col_score
            
    # Ordenar pelos melhores scores combinados
    sorted_hybrid = sorted(hybrid_scores.items(), key=lambda x: x[1], reverse=True)[:request.limit]
    recommended_titles = [item[0] for item in sorted_hybrid]
    
    resultado = df[df['title'].isin(recommended_titles)][['title', 'artist', 'the genre of the track', 'Popularity']].to_dict(orient="records")
    return {"recomendacoes": resultado}

# API 5: Recomendação por Popularidade/Ano
@app.get("/recommendations/popular")
async def popular_recommendations(year: Optional[int] = None, genre: Optional[str] = None, limit: int = 5):
    """Retorna músicas populares filtradas por ano ou gênero"""
    filtered_df = df.copy()
    
    if year:
        filtered_df = filtered_df[filtered_df['year'] == year]
    if genre:
        filtered_df = filtered_df[filtered_df['the genre of the track'].str.lower() == genre.lower()]
        
    filtered_df = filtered_df.sort_values(by='Popularity', ascending=False).head(limit)
    
    if filtered_df.empty:
        raise HTTPException(status_code=404, detail="Nenhuma música encontrada com os filtros especificados")
    
    return {"recomendacoes": filtered_df[['title', 'artist', 'the genre of the track', 'year', 'Popularity']].to_dict(orient="records")}