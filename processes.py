"""
Nova Kar — Blueprint de Processos
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Process, Vehicle, ActivityLog
from datetime import datetime

processes_bp = Blueprint('processes', __name__, url_prefix='/processes')


def log_activity(user_id, action, details='', ip=''):
    """Registra ação no log de atividades."""
    log = ActivityLog(user_id=user_id, action=action, details=details, ip_address=ip)
    db.session.add(log)
    db.session.commit()


@processes_bp.route('/')
@login_required
def index():
    """Listagem de processos com filtros."""
    tipo_filter = request.args.get('tipo', '')
    status_filter = request.args.get('status', '')
    search = request.args.get('q', '').strip()

    query = Process.query

    if tipo_filter:
        query = query.filter_by(tipo=tipo_filter)
    if status_filter:
        query = query.filter_by(status=status_filter)

    if search:
        like = f'%{search}%'
        # Buscar pelo veículo associado
        vehicle_ids = [v.id for v in Vehicle.query.filter(
            db.or_(
                Vehicle.placa.ilike(like),
                Vehicle.modelo.ilike(like),
            )
        ).all()]
        query = query.filter(
            db.or_(
                Process.descricao.ilike(like),
                Process.responsavel.ilike(like),
                Process.vehicle_id.in_(vehicle_ids) if vehicle_ids else False,
            )
        )

    processes = query.order_by(Process.updated_at.desc()).all()

    # Contadores
    counts = {
        'total': Process.query.count(),
        'em_andamento': Process.query.filter_by(status='em_andamento').count(),
        'concluido': Process.query.filter_by(status='concluido').count(),
        'cancelado': Process.query.filter_by(status='cancelado').count(),
    }

    return render_template('processes.html', processes=processes, counts=counts,
                           tipo_filter=tipo_filter, status_filter=status_filter, search=search)


@processes_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """Criar novo processo."""
    vehicles = Vehicle.query.order_by(Vehicle.placa).all()

    if request.method == 'POST':
        vehicle_id = request.form.get('vehicle_id', type=int)
        tipo = request.form.get('tipo', '')
        descricao = request.form.get('descricao', '').strip()
        responsavel = request.form.get('responsavel', '').strip()

        if not vehicle_id or not tipo:
            flash('Selecione um veículo e um tipo de processo.', 'error')
            return render_template('process_form.html', process=None, vehicles=vehicles, editing=False)

        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle:
            flash('Veículo não encontrado.', 'error')
            return render_template('process_form.html', process=None, vehicles=vehicles, editing=False)

        process = Process(
            vehicle_id=vehicle_id,
            tipo=tipo,
            status='em_andamento',
            descricao=descricao,
            responsavel=responsavel
        )

        # Atualizar status do veículo conforme tipo de processo
        if tipo == 'vistoria':
            vehicle.status = 'em_vistoria'
        elif tipo == 'manutencao':
            vehicle.status = 'em_manutencao'

        db.session.add(process)
        db.session.commit()

        log_activity(current_user.id, 'PROCESS_CREATED',
                     f'Processo {process.tipo_display} criado para {vehicle.placa}',
                     request.remote_addr)

        flash(f'Processo de {process.tipo_display} criado para {vehicle.placa}!', 'success')
        return redirect(url_for('processes.index'))

    return render_template('process_form.html', process=None, vehicles=vehicles, editing=False)


@processes_bp.route('/<int:process_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(process_id):
    """Editar processo existente."""
    process = Process.query.get_or_404(process_id)
    vehicles = Vehicle.query.order_by(Vehicle.placa).all()

    if request.method == 'POST':
        process.tipo = request.form.get('tipo', process.tipo)
        process.descricao = request.form.get('descricao', '').strip()
        process.responsavel = request.form.get('responsavel', '').strip()
        process.updated_at = datetime.utcnow()

        db.session.commit()

        log_activity(current_user.id, 'PROCESS_UPDATED',
                     f'Processo #{process.id} atualizado ({process.tipo_display})',
                     request.remote_addr)

        flash('Processo atualizado!', 'success')
        return redirect(url_for('processes.index'))

    return render_template('process_form.html', process=process, vehicles=vehicles, editing=True)


@processes_bp.route('/<int:process_id>/status', methods=['POST'])
@login_required
def update_status(process_id):
    """Atualizar status do processo."""
    process = Process.query.get_or_404(process_id)
    new_status = request.form.get('status', '')

    if new_status not in ('em_andamento', 'concluido', 'cancelado'):
        flash('Status inválido.', 'error')
        return redirect(url_for('processes.index'))

    old_status = process.status
    process.status = new_status
    process.updated_at = datetime.utcnow()

    # Se concluído, devolver veículo ao estoque
    vehicle = Vehicle.query.get(process.vehicle_id)
    if vehicle and new_status == 'concluido':
        if process.tipo == 'venda':
            vehicle.status = 'vendido'
        else:
            vehicle.status = 'estoque'
    elif vehicle and new_status == 'cancelado':
        vehicle.status = 'estoque'

    db.session.commit()

    log_activity(current_user.id, 'PROCESS_STATUS_CHANGED',
                 f'Processo #{process.id}: {old_status} → {new_status}',
                 request.remote_addr)

    flash(f'Status atualizado para {process.status_display}.', 'success')
    return redirect(url_for('processes.index'))
