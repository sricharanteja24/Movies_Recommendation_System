"""
SQLAlchemy ORM models for the Movie Recommendation System.

Tables:
    movies       - Core movie data (title, overview, poster, year, rating)
    genres       - Genre lookup table
    movie_genres - Many-to-many: movies ↔ genres
    ratings      - User ratings from the MovieLens dataset
"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    movielens_id = Column(Integer, unique=True, nullable=False, index=True)
    tmdb_id = Column(Integer, nullable=True, index=True)
    title = Column(String, nullable=False, index=True)
    overview = Column(Text, nullable=True)
    poster_path = Column(String, nullable=True)
    release_year = Column(Integer, nullable=True)
    vote_average = Column(Float, default=0.0, nullable=False)
    genres_str = Column(String, nullable=True)  # Raw pipe-separated genres, e.g. "Action|Drama"

    genres = relationship(
        "MovieGenre",
        back_populates="movie",
        cascade="all, delete-orphan",
        lazy="joined",
    )
    ratings = relationship(
        "Rating",
        back_populates="movie",
        cascade="all, delete-orphan",
    )


class Genre(Base):
    __tablename__ = "genres"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)

    movies = relationship("MovieGenre", back_populates="genre")


class MovieGenre(Base):
    __tablename__ = "movie_genres"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    genre_id = Column(Integer, ForeignKey("genres.id"), nullable=False)

    movie = relationship("Movie", back_populates="genres")
    genre = relationship("Genre", back_populates="movies", lazy="joined")


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    rating = Column(Float, nullable=False)

    movie = relationship("Movie", back_populates="ratings")
