"""
Nova Kar — Blueprint de Administração
Painel exclusivo do admin para gerenciamento de usuários e acesso a logs.
"""
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from models import db, User, ActivityLog

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator que exige role 'admin' para acessar a rota."""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated


def log_activity(user_id, action, details='', ip=''):
    """Registra ação no log de atividades."""
    log = ActivityLog(user_id=user_id, action=action, details=details, ip_address=ip)
    db.session.add(log)
    db.session.commit()


# ─── Painel Admin ───
@admin_bp.route('/')
@admin_required
def panel():
    """Painel administrativo principal."""
    users = User.query.order_by(User.created_at.desc()).all()
    total_users = len(users)
    active_users = sum(1 for u in users if u.active)
    return render_template('admin_panel.html', users=users,
                           total_users=total_users, active_users=active_users)


# ─── Criar Usuário ───
@admin_bp.route('/users/new', methods=['GET', 'POST'])
@admin_required
def create_user():
    """Criar novo usuário."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        nome_completo = request.form.get('nome_completo', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        role = request.form.get('role', 'operador')

        # Validações
        if not username or not password:
            flash('Usuário e senha são obrigatórios.', 'error')
            return render_template('admin_user_form.html', user=None, editing=False)

        if len(username) < 3:
            flash('Usuário deve ter pelo menos 3 caracteres.', 'error')
            return render_template('admin_user_form.html', user=None, editing=False)

        if len(password) < 4:
            flash('Senha deve ter pelo menos 4 caracteres.', 'error')
            return render_template('admin_user_form.html', user=None, editing=False)

        if password != password_confirm:
            flash('Senhas não conferem.', 'error')
            return render_template('admin_user_form.html', user=None, editing=False)

        if User.query.filter_by(username=username).first():
            flash(f'Usuário "{username}" já existe.', 'error')
            return render_template('admin_user_form.html', user=None, editing=False)

        if role not in ('admin', 'operador'):
            role = 'operador'

        user = User(
            username=username,
            nome_completo=nome_completo,
            role=role
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        log_activity(current_user.id, 'USER_CREATED',
                     f'Usuário criado: {username} ({role})',
                     request.remote_addr)

        flash(f'Usuário "{username}" criado com sucesso!', 'success')
        return redirect(url_for('admin.panel'))

    return render_template('admin_user_form.html', user=None, editing=False)


# ─── Editar Usuário ───
@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    """Editar usuário existente."""
    user = User.query.get_or_404(user_id)

    if request.method == 'POST':
        user.nome_completo = request.form.get('nome_completo', '').strip()
        user.role = request.form.get('role', user.role)

        if user.role not in ('admin', 'operador'):
            user.role = 'operador'

        # Alterar senha (se fornecida)
        new_password = request.form.get('password', '').strip()
        if new_password:
            if len(new_password) < 4:
                flash('Senha deve ter pelo menos 4 caracteres.', 'error')
                return render_template('admin_user_form.html', user=user, editing=True)
            password_confirm = request.form.get('password_confirm', '')
            if new_password != password_confirm:
                flash('Senhas não conferem.', 'error')
                return render_template('admin_user_form.html', user=user, editing=True)
            user.set_password(new_password)

        db.session.commit()

        log_activity(current_user.id, 'USER_UPDATED',
                     f'Usuário atualizado: {user.username}',
                     request.remote_addr)

        flash(f'Usuário "{user.username}" atualizado!', 'success')
        return redirect(url_for('admin.panel'))

    return render_template('admin_user_form.html', user=user, editing=True)


# ─── Ativar/Desativar Usuário ───
@admin_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@admin_required
def toggle_user(user_id):
    """Ativar ou desativar um usuário."""
    user = User.query.get_or_404(user_id)

    # Não permitir desativar o próprio admin
    if user.id == current_user.id:
        flash('Você não pode desativar sua própria conta.', 'error')
        return redirect(url_for('admin.panel'))

    user.active = not user.active
    db.session.commit()

    status = 'ativado' if user.active else 'desativado'
    log_activity(current_user.id, 'USER_TOGGLED',
                 f'Usuário {status}: {user.username}',
                 request.remote_addr)

    flash(f'Usuário "{user.username}" {status}.', 'success')
    return redirect(url_for('admin.panel'))


# ─── Logs (somente admin) ───
@admin_bp.route('/logs')
@admin_required
def logs():
    """Logs de atividade — acesso exclusivo do admin."""
    logs_list = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(200).all()
    return render_template('logs.html', logs=logs_list)
