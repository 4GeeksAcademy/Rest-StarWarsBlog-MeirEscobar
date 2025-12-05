from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, Integer, ForeignKey, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List # Necesario para las relaciones Many-to-Many

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(250), nullable=False) # Aumentado el tamaño
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False, default=True)

    # Relaciones para acceder a los favoritos del usuario (Backref)
    favorite_people: Mapped[List['FavoritePeople']] = relationship(back_populates='user')
    favorite_planets: Mapped[List['FavoritePlanet']] = relationship(back_populates='user')

    def __repr__(self):
        return f'<User {self.email}>'

    def serialize(self):
        # También incluye los favoritos en el serialize (opcional, pero útil)
        return {
            "id": self.id,
            "email": self.email,
            "favorites": {
                "people": [fav.serialize() for fav in self.favorite_people],
                "planets": [fav.serialize() for fav in self.favorite_planets]
            }
        }

class People(db.Model):
    __tablename__ = 'people'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=True)
    mass: Mapped[int] = mapped_column(Integer, nullable=True)
    # Puedes añadir más columnas según la SWAPI (hair_color, skin_color, etc.)

    # Relación inversa (opcional) para saber qué favoritos apuntan a este personaje
    favorites: Mapped[List['FavoritePeople']] = relationship(back_populates='people')

    def __repr__(self):
        return f'<People {self.name}>'

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "height": self.height,
            "mass": self.mass,
            # Incluye todas tus columnas aquí
        }

class Planet(db.Model):
    __tablename__ = 'planet'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    population: Mapped[int] = mapped_column(BigInteger, nullable=True) # Usamos BigInteger para números grandes
    diameter: Mapped[int] = mapped_column(Integer, nullable=True)
    terrain: Mapped[str] = mapped_column(String(100), nullable=True)
    climate: Mapped[str] = mapped_column(String(100), nullable=True)
    
    # Relación inversa (opcional)
    favorites: Mapped[List['FavoritePlanet']] = relationship(back_populates='planet')

    def __repr__(self):
        return f'<Planet {self.name}>'

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "population": self.population,
            "diameter": self.diameter,
            "terrain": self.terrain,
            "climate": self.climate
        }

class FavoritePeople(db.Model):
    __tablename__ = 'favorite_people'
    id: Mapped[int] = mapped_column(primary_key=True)
    
    # Clave Foránea a User
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), nullable=False)
    user: Mapped['User'] = relationship(back_populates='favorite_people')

    # Clave Foránea a People (Personaje)
    people_id: Mapped[int] = mapped_column(ForeignKey('people.id'), nullable=False)
    people: Mapped['People'] = relationship(back_populates='favorites')

    # Añadimos una restricción de unicidad para evitar duplicados
    __table_args__ = (db.UniqueConstraint('user_id', 'people_id', name='uq_user_people_favorite'),)


    def __repr__(self):
        return f'<FavoritePeople User:{self.user_id} - People:{self.people_id}>'

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "people_id": self.people_id,
            "people_name": self.people.name # Útil para el Front-end
        }

class FavoritePlanet(db.Model):
    __tablename__ = 'favorite_planet'
    id: Mapped[int] = mapped_column(primary_key=True)
    
    # Clave Foránea a User
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), nullable=False)
    user: Mapped['User'] = relationship(back_populates='favorite_planets')

    # Clave Foránea a Planet
    planet_id: Mapped[int] = mapped_column(ForeignKey('planet.id'), nullable=False)
    planet: Mapped['Planet'] = relationship(back_populates='favorites')

    # Añadimos una restricción de unicidad para evitar duplicados
    __table_args__ = (db.UniqueConstraint('user_id', 'planet_id', name='uq_user_planet_favorite'),)


    def __repr__(self):
        return f'<FavoritePlanet User:{self.user_id} - Planet:{self.planet_id}>'

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "planet_id": self.planet_id,
            "planet_name": self.planet.name # Útil para el Front-end
        }