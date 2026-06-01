"""
Nova Kar — Blueprint de Autenticação
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, ActivityLog

auth_bp = Blueprint('auth', __name__)


def log_activity(user_id, action, details='', ip=''):
    """Registra ação no log de atividades."""
    log = ActivityLog(
        user_id=user_id,
        action=action,
        details=details,
        ip_address=ip
    )
    db.session.add(log)
    db.session.commit()


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        ip = request.remote_addr or ''

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            if not user.active:
                flash('Conta desativada. Contate o administrador.', 'error')
                log_activity(user.id, 'LOGIN_BLOCKED', f'Conta desativada: {username}', ip)
                return render_template('login.html')

            login_user(user)
            log_activity(user.id, 'LOGIN', f'Login realizado: {username}', ip)
            flash(f'Bem-vindo, {user.nome_completo or user.username}!', 'success')

            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Usuário ou senha incorretos.', 'error')
            log_activity(None, 'LOGIN_FAILED', f'Tentativa falha: {username}', ip)

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    ip = request.remote_addr or ''
    log_activity(current_user.id, 'LOGOUT', f'Logout: {current_user.username}', ip)
    logout_user()
    flash('Sessão encerrada.', 'info')
    return redirect(url_for('auth.login'))
