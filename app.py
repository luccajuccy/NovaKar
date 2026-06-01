from flask import Flask, abort, redirect, render_template, url_for
from flask_login import LoginManager, current_user, login_required

from config import Config
from models import ActivityLog, Process, User, Vehicle, db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'connect_args': {'check_same_thread': False},
    }

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Faca login para acessar o sistema.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from admin import admin_bp
    from auth import auth_bp
    from processes import processes_bp
    from search import search_bp
    from vehicles import vehicles_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(vehicles_bp)
    app.register_blueprint(processes_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(search_bp)

    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return redirect(url_for('auth.login'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        stats = {
            'vehicles_total': Vehicle.query.count(),
            'vehicles_estoque': Vehicle.query.filter_by(status='estoque').count(),
            'vehicles_vistoria': Vehicle.query.filter_by(status='em_vistoria').count(),
            'vehicles_manutencao': Vehicle.query.filter_by(status='em_manutencao').count(),
            'vehicles_vendido': Vehicle.query.filter_by(status='vendido').count(),
            'processes_andamento': Process.query.filter_by(status='em_andamento').count(),
            'processes_concluido': Process.query.filter_by(status='concluido').count(),
        }

        recent_logs = []
        if current_user.role == 'admin':
            recent_logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(15).all()

        recent_vehicles = Vehicle.query.order_by(Vehicle.created_at.desc()).limit(5).all()
        return render_template(
            'dashboard.html',
            stats=stats,
            recent_logs=recent_logs,
            recent_vehicles=recent_vehicles,
        )

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            'error.html',
            code=403,
            title='Acesso negado',
            message='Voce nao tem permissao para acessar esta pagina.',
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            'error.html',
            code=404,
            title='Nao encontrado',
            message='A pagina que voce procura nao existe.',
        ), 404

    with app.app_context():
        db.create_all()
        admin_username = Config.BOOTSTRAP_ADMIN_USERNAME
        admin_password = Config.BOOTSTRAP_ADMIN_PASSWORD
        admin = User.query.filter_by(username=admin_username).first()
        if not admin and admin_password:
            admin = User(username=admin_username, nome_completo='Administrador', role='admin')
            admin.set_password(admin_password)
            db.session.add(admin)
            db.session.commit()
            print(f'[Nova Kar] Bootstrap admin created: {admin_username}')
        elif not admin:
            print('[Nova Kar] No admin user exists. Set NOVAKAR_ADMIN_PASSWORD before first run to create one.')

    return app


if __name__ == '__main__':
    app = create_app()
    print('=' * 50)
    print('  NOVA KAR - Sistema Interno')
    print(f'  Local: http://127.0.0.1:{Config.PORT}')
    print(f'  Host:  http://{Config.HOST}:{Config.PORT}')
    print('=' * 50)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, threaded=True)
