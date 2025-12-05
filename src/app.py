"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, FavoritePeople, FavoritePlanet

# Importamos todos los modelos de la base de datos
from models import db, User, People, Planet, FavoritePeople, FavoritePlanet 

app = Flask(__name__)
app.url_map.strict_slashes = False

# Configuración de la Base de Datos
db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)


# SIMULACIÓN DE USUARIO LOGUEADO

TEST_USER_ID = 1



@app.route('/people', methods=['GET'])
def list_people():
    all_people = db.session.execute(db.select(People)).scalars().all()
    results = [person.serialize() for person in all_people]
    return jsonify(results), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_single_people(people_id):
    person = db.session.get(People, people_id)
    if person is None:
        return jsonify({"msg": f"Character with ID {people_id} not found"}), 404
    return jsonify(person.serialize()), 200

@app.route('/planets', methods=['GET'])
def list_planets():
    all_planets = db.session.execute(db.select(Planet)).scalars().all()
    results = [planet.serialize() for planet in all_planets]
    return jsonify(results), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_single_planet(planet_id):
    planet = db.session.get(Planet, planet_id)
    if planet is None:
        return jsonify({"msg": f"Planet with ID {planet_id} not found"}), 404
    return jsonify(planet.serialize()), 200



@app.route('/users', methods=['GET'])
def list_users():
    all_users = db.session.execute(db.select(User)).scalars().all()
    results = [user.serialize() for user in all_users]
    return jsonify(results), 200

@app.route('/users/favorites', methods=['GET'])
def list_user_favorites():
    user = db.session.get(User, TEST_USER_ID)
    if user is None:
        return jsonify({"msg": "Test user not found, create user 1 in admin."}), 404

    return jsonify(user.serialize()['favorites']), 200


@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    if db.session.get(Planet, planet_id) is None:
        return jsonify({"msg": f"Planet {planet_id} not found"}), 404

    new_fav = FavoritePlanet(user_id=TEST_USER_ID, planet_id=planet_id)
    
    try:
        db.session.add(new_fav)
        db.session.commit()
        return jsonify({"msg": f"Planet {planet_id} added to favorites"}), 201
    except Exception:
        return jsonify({"msg": "Favorite planet already exists for this user."}), 400


@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    fav_to_delete = db.session.execute(
        db.select(FavoritePlanet).filter_by(user_id=TEST_USER_ID, planet_id=planet_id)
    ).scalar_one_or_none()

    if fav_to_delete is None:
        return jsonify({"msg": f"Favorite planet {planet_id} not found"}), 404

    db.session.delete(fav_to_delete)
    db.session.commit()
    
    return jsonify({"msg": f"Favorite planet {planet_id} deleted successfully"}), 200


@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    if db.session.get(People, people_id) is None:
        return jsonify({"msg": f"Character {people_id} not found"}), 404

    new_fav = FavoritePeople(user_id=TEST_USER_ID, people_id=people_id)
    
    try:
        db.session.add(new_fav)
        db.session.commit()
        return jsonify({"msg": f"Character {people_id} added to favorites"}), 201
    except Exception:
        return jsonify({"msg": "Favorite character already exists for this user."}), 400


@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    fav_to_delete = db.session.execute(
        db.select(FavoritePeople).filter_by(user_id=TEST_USER_ID, people_id=people_id)
    ).scalar_one_or_none()

    if fav_to_delete is None:
        return jsonify({"msg": f"Favorite character {people_id} not found"}), 404

    db.session.delete(fav_to_delete)
    db.session.commit()
    
    return jsonify({"msg": f"Favorite character {people_id} deleted successfully"}), 200



# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)