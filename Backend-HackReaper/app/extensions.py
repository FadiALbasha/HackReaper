from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

# Central extension objects. They are initialized inside create_app().
db = SQLAlchemy()
migrate = Migrate()
cors = CORS()
