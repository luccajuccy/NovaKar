"""
Nova Kar — Modelos de Dados (SQLAlchemy)
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Usuário do sistema interno."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    nome_completo = db.Column(db.String(150), nullable=False, default='')
    role = db.Column(db.String(20), nullable=False, default='operador')  # admin, operador
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacionamentos
    observations = db.relationship('Observation', backref='user', lazy='dynamic')
    logs = db.relationship('ActivityLog', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Vehicle(db.Model):
    """Veículo cadastrado na concessionária."""
    __tablename__ = 'vehicles'

    id = db.Column(db.Integer, primary_key=True)
    placa = db.Column(db.String(10), unique=True, nullable=False, index=True)
    fabricante = db.Column(db.String(80), nullable=False, default='Chevrolet')
    modelo = db.Column(db.String(100), nullable=False)
    ano = db.Column(db.String(20), nullable=False)  # ex: "1978/1978"
    versao_motor = db.Column(db.String(100), default='')
    cor = db.Column(db.String(50), default='')
    chassi = db.Column(db.String(50), default='')
    renavam = db.Column(db.String(30), default='')
    km = db.Column(db.String(30), default='')
    em_nome_novakar = db.Column(db.Boolean, default=True)
    proprietario_nome = db.Column(db.String(150), default='')
    proprietario_telefone = db.Column(db.String(30), default='')

    # Status: estoque, vendido, em_vistoria, em_manutencao
    status = db.Column(db.String(20), nullable=False, default='estoque', index=True)

    # Fluxo
    fluxo = db.Column(db.String(20), default='entrada')  # entrada / saida
    data_chegada = db.Column(db.String(50), default='')
    trouxe_nome = db.Column(db.String(150), default='')
    trouxe_telefone = db.Column(db.String(30), default='')

    # Ficha
    numero_ficha = db.Column(db.String(20), default='')
    motor_cadastrado_ok = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    observations = db.relationship('Observation', backref='vehicle', lazy='dynamic',
                                   order_by='Observation.created_at.desc()')
    processes = db.relationship('Process', backref='vehicle', lazy='dynamic',
                                order_by='Process.created_at.desc()')

    @property
    def status_display(self):
        mapa = {
            'estoque': 'Em Estoque',
            'vendido': 'Vendido',
            'em_vistoria': 'Em Vistoria',
            'em_manutencao': 'Em Manutenção',
        }
        return mapa.get(self.status, self.status)

    def __repr__(self):
        return f'<Vehicle {self.placa} - {self.modelo}>'


class Process(db.Model):
    """Processo vinculado a um veículo (compra, venda, vistoria, manutenção)."""
    __tablename__ = 'processes'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # compra, venda, vistoria, manutencao
    status = db.Column(db.String(20), nullable=False, default='em_andamento')  # em_andamento, concluido, cancelado
    descricao = db.Column(db.Text, default='')
    responsavel = db.Column(db.String(150), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def tipo_display(self):
        mapa = {
            'compra': 'Compra',
            'venda': 'Venda',
            'vistoria': 'Vistoria',
            'manutencao': 'Manutenção',
        }
        return mapa.get(self.tipo, self.tipo)

    @property
    def status_display(self):
        mapa = {
            'em_andamento': 'Em Andamento',
            'concluido': 'Concluído',
            'cancelado': 'Cancelado',
        }
        return mapa.get(self.status, self.status)

    def __repr__(self):
        return f'<Process {self.tipo} - Vehicle {self.vehicle_id}>'


class Observation(db.Model):
    """Observação associada a um veículo."""
    __tablename__ = 'observations'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Observation {self.id} - Vehicle {self.vehicle_id}>'


class ActivityLog(db.Model):
    """Log de atividade do sistema para auditoria."""
    __tablename__ = 'activity_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text, default='')
    ip_address = db.Column(db.String(50), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ActivityLog {self.action} by User {self.user_id}>'
