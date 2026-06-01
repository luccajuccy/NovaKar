import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'change-this-local-development-secret')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(DATA_DIR, "novakar.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = os.environ.get('NOVAKAR_DEBUG', '0') == '1'
    HOST = os.environ.get('NOVAKAR_HOST', '127.0.0.1')
    PORT = int(os.environ.get('NOVAKAR_PORT', '5000'))
    BOOTSTRAP_ADMIN_USERNAME = os.environ.get('NOVAKAR_ADMIN_USERNAME', 'admin')
    BOOTSTRAP_ADMIN_PASSWORD = os.environ.get('NOVAKAR_ADMIN_PASSWORD')
