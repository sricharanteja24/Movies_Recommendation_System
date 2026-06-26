# 🎬 CineMatch — Movie Recommendation System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-5-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)

A full-stack movie recommendation system combining **Content-Based Filtering** and **Collaborative Filtering** into a **Hybrid ML Engine**, built on the MovieLens dataset.

</div>

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔍 **Smart Search** | Partial, case-insensitive movie title search |
| 🎥 **Movie Details** | Poster, overview, genres, rating, release year |
| 🤖 **Hybrid Recommendations** | TF-IDF Cosine Similarity (60%) + SVD Latent Factors (40%) |
| 🌐 **TMDB Integration** | Fetches real posters and overviews |
| ⚡ **Fast API** | FastAPI with SQLite — zero infrastructure needed |
| 🎨 **Modern UI** | Dark cinematic theme with glassmorphism cards |

---

## 📸 Screenshots

> Search any movie by partial name — results appear with posters, ratings, and genres.

| Home — Search | Movie Detail | Recommendations |
|---|---|---|
| ![Home](docs/home.png) | ![Detail](docs/detail.png) | ![Recs](docs/recommendations.png) |

*(Run the app to see the live UI)*

---

## 🧠 Recommendation Engine

```
User clicks a movie
        │
        ▼
  ┌─────────────────────────────────────────┐
  │           Hybrid ML Engine              │
  │                                         │
  │  Content-Based (60%)                    │
  │  ┌─────────────────────────────┐        │
  │  │ TF-IDF on genres + overview │        │
  │  │ → Cosine Similarity Matrix  │        │
  │  └─────────────────────────────┘        │
  │              +                          │
  │  Collaborative (40%)                    │
  │  ┌─────────────────────────────┐        │
  │  │ Surprise SVD on ratings     │        │
  │  │ → Item Latent Factor Sim.   │        │
  │  └─────────────────────────────┘        │
  │                                         │
  │  Rank-Based Score Fusion                │
  │  → Top 10 Recommendations               │
  └─────────────────────────────────────────┘
```

### Algorithm Details

**Content-Based Filtering**
- Feature text: `genres + TMDB overview + title`
- `TF-IDF Vectorizer` (15k features, bigrams, sublinear TF)
- Pairwise cosine similarity computed in memory-efficient batches
- Top-20 similar movies precomputed per movie → stored as `top_n_similar.pkl`

**Collaborative Filtering**
- `Surprise SVD` with 100 latent factors, trained on 100k MovieLens ratings
- Item-to-item similarity via cosine similarity on item latent factor vectors (`qi`)
- Falls back to content-based if the movie is not in the training set

**Hybrid Fusion**
- Rank-based score: `score(item, rank) = (pool_size - rank) × weight`
- Content weight: **0.6**, Collaborative weight: **0.4**
- Union of both candidate pools → sorted by combined score → top-10 returned

---

## 📁 Project Structure

```
Movie_Recommendation_System/
│
├── backend/                    # FastAPI backend
│   ├── main.py                 # Application entry point (CORS, routers)
│   ├── database.py             # SQLAlchemy engine + session factory
│   ├── models.py               # ORM models: Movie, Genre, MovieGenre, Rating
│   ├── schemas.py              # Pydantic response schemas
│   ├── crud.py                 # Database query functions
│   ├── seed_db.py              # Seed script: downloads MovieLens + optional TMDB
│   └── routers/
│       ├── search.py           # GET /search?query=
│       ├── movies.py           # GET /movie/{id}
│       └── recommendations.py  # GET /recommend/{id}
│
├── ml/                         # Machine Learning engine
│   ├── content_based.py        # TF-IDF cosine similarity recommendations
│   ├── collaborative.py        # SVD latent factor recommendations
│   ├── hybrid.py               # Weighted rank fusion of both engines
│   ├── train.py                # Training script → saves model .pkl files
│   └── utils.py                # TMDB image URL helpers
│
├── frontend/                   # React + Vite + Tailwind CSS
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Home.jsx        # Search + results grid
│   │   │   └── MovieDetail.jsx # Movie info + recommendations
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── MovieCard.jsx
│   │   │   ├── SearchBar.jsx
│   │   │   ├── RecommendationGrid.jsx
│   │   │   └── LoadingSkeleton.jsx
│   │   └── api/
│   │       └── movieApi.js     # Axios API client
│   └── ...config files
│
├── dataset/                    # MovieLens CSV files (auto-downloaded)
├── models/                     # Trained .pkl model files (auto-generated)
├── requirements.txt
└── README.md
```

---

## 🚀 Installation & Setup

### Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Git**

### Step 1 — Clone the repository

```bash
git clone https://github.com/your-username/movie-recommendation-system.git
cd movie-recommendation-system
```

### Step 2 — Set up the Python environment

```bash
# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3 — Configure TMDB API Key (Optional but recommended)

Without the key the app works fully, but movies won't have posters or overviews.

1. Get a free API key at [https://www.themoviedb.org/settings/api](https://www.themoviedb.org/settings/api)
2. Create a `.env` file in the project root:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

3. Edit `.env` and replace `your_tmdb_api_key_here` with your actual key.

### Step 4 — Seed the database

```bash
# Fast seed (no posters/overviews, ~30 seconds)
python backend/seed_db.py

# With TMDB posters + overviews for top 500 movies (~2–3 minutes)
python backend/seed_db.py --with-tmdb --tmdb-limit 500
```

This automatically downloads the MovieLens Latest Small dataset (~3 MB).

### Step 5 — Train the ML models

```bash
python ml/train.py
```

This builds the TF-IDF matrix, cosine similarity data, and trains the SVD model.
Training time: **~1–2 minutes** for 9,000 movies.

### Step 6 — Install frontend dependencies

```bash
cd frontend
npm install
```

---

## ▶️ Running the Application

### Backend

```bash
# From the backend/ directory
cd backend
uvicorn main:app --reload
```

The API will be available at:
- **API**: `http://localhost:8000`
- **Interactive docs (Swagger)**: `http://localhost:8000/docs`

### Frontend

```bash
# From the frontend/ directory (in a separate terminal)
cd frontend
npm run dev
```

The app will be available at: **`http://localhost:5173`**

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/search?query=batman` | Search movies by title (partial, case-insensitive) |
| `GET` | `/movie/{id}` | Get full movie details |
| `GET` | `/recommend/{id}` | Get 10 hybrid ML recommendations |
| `GET` | `/` | Health check |
| `GET` | `/docs` | Swagger interactive API docs |

### Example Responses

**Search** — `GET /search?query=bat`
```json
{
  "results": [
    {
      "id": 1,
      "title": "Batman Begins",
      "release_year": 2005,
      "vote_average": 7.9,
      "genres": ["Action", "Crime", "Drama"],
      "poster_path": "/qJ2tW6WMUDux911r6m7haRef0WH.jpg"
    }
  ],
  "total": 8
}
```

**Recommendations** — `GET /recommend/1`
```json
{
  "movie_id": 1,
  "recommendations": [
    {
      "id": 42,
      "title": "The Dark Knight",
      "release_year": 2008,
      "vote_average": 9.0,
      ...
    }
  ]
}
```

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, Axios, React Router v6, Lucide React |
| **Backend** | Python 3.10+, FastAPI, SQLAlchemy, Pydantic v2, Uvicorn |
| **Database** | SQLite (via SQLAlchemy ORM) |
| **ML — Content** | scikit-learn (TF-IDF, Cosine Similarity), Joblib |
| **ML — Collab** | Surprise (SVD), Pandas, NumPy |
| **Dataset** | MovieLens Latest Small (~9,000 movies, 100,000 ratings) |
| **Movie Data** | TMDB API (posters, overviews) |

---

## 📊 Dataset

**MovieLens Latest Small** by GroupLens Research (University of Minnesota)

| File | Size | Content |
|---|---|---|
| `movies.csv` | ~400 KB | 9,742 movies with titles and genres |
| `ratings.csv` | ~2.5 MB | 100,836 ratings from 610 users |
| `links.csv` | ~200 KB | MovieLens ↔ TMDB ID mappings |

The dataset is automatically downloaded by `seed_db.py`.

---

## 🔧 Configuration

| Variable | File | Description |
|---|---|---|
| `TMDB_API_KEY` | `.env` | TMDB API key for posters and overviews |
| `CONTENT_WEIGHT` | `ml/hybrid.py` | Weight for content-based model (default: 0.6) |
| `COLLAB_WEIGHT` | `ml/hybrid.py` | Weight for collaborative model (default: 0.4) |
| `n_factors` | `ml/train.py` | SVD latent factors (default: 100) |

---

## 🤝 Contributing

This project is designed as a GitHub portfolio piece. Feel free to fork and extend:

- Add user authentication and personal rating history
- Implement more sophisticated hybrid strategies
- Add filters for genre, year, and rating range
- Extend to the full MovieLens 25M dataset

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with ❤️ using **FastAPI** + **React** + **Scikit-learn** + **Surprise**

</div>
