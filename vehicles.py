"""
Nova Kar — Blueprint de Veículos
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Vehicle, Observation, ActivityLog
from datetime import datetime

vehicles_bp = Blueprint('vehicles', __name__, url_prefix='/vehicles')


def log_activity(user_id, action, details='', ip=''):
    """Registra ação no log de atividades."""
    log = ActivityLog(user_id=user_id, action=action, details=details, ip_address=ip)
    db.session.add(log)
    db.session.commit()


@vehicles_bp.route('/')
@login_required
def index():
    """Listagem de veículos com filtros."""
    status_filter = request.args.get('status', '')
    search = request.args.get('q', '').strip()

    query = Vehicle.query

    if status_filter:
        query = query.filter_by(status=status_filter)

    if search:
        like = f'%{search}%'
        query = query.filter(
            db.or_(
                Vehicle.placa.ilike(like),
                Vehicle.modelo.ilike(like),
                Vehicle.fabricante.ilike(like),
                Vehicle.cor.ilike(like),
                Vehicle.chassi.ilike(like),
            )
        )

    vehicles = query.order_by(Vehicle.updated_at.desc()).all()

    # Contadores para os cards
    counts = {
        'total': Vehicle.query.count(),
        'estoque': Vehicle.query.filter_by(status='estoque').count(),
        'em_vistoria': Vehicle.query.filter_by(status='em_vistoria').count(),
        'em_manutencao': Vehicle.query.filter_by(status='em_manutencao').count(),
        'vendido': Vehicle.query.filter_by(status='vendido').count(),
    }

    return render_template('vehicles.html', vehicles=vehicles, counts=counts,
                           status_filter=status_filter, search=search)


@vehicles_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """Cadastro de novo veículo."""
    if request.method == 'POST':
        placa = request.form.get('placa', '').strip().upper()

        # Verificar se placa já existe
        existing = Vehicle.query.filter_by(placa=placa).first()
        if existing:
            flash(f'Já existe um veículo com a placa {placa}.', 'error')
            return render_template('vehicle_form.html', vehicle=None, editing=False)

        vehicle = Vehicle(
            placa=placa,
            fabricante=request.form.get('fabricante', 'Chevrolet').strip(),
            modelo=request.form.get('modelo', '').strip(),
            ano=request.form.get('ano', '').strip(),
            versao_motor=request.form.get('versao_motor', '').strip(),
            cor=request.form.get('cor', '').strip(),
            chassi=request.form.get('chassi', '').strip(),
            renavam=request.form.get('renavam', '').strip(),
            km=request.form.get('km', '').strip(),
            em_nome_novakar=request.form.get('em_nome_novakar') == 'sim',
            proprietario_nome=request.form.get('proprietario_nome', '').strip(),
            proprietario_telefone=request.form.get('proprietario_telefone', '').strip(),
            status=request.form.get('status', 'estoque'),
            fluxo=request.form.get('fluxo', 'entrada'),
            data_chegada=request.form.get('data_chegada', '').strip(),
            trouxe_nome=request.form.get('trouxe_nome', '').strip(),
            trouxe_telefone=request.form.get('trouxe_telefone', '').strip(),
            numero_ficha=request.form.get('numero_ficha', '').strip(),
            motor_cadastrado_ok=request.form.get('motor_cadastrado_ok') == 'sim',
        )

        db.session.add(vehicle)
        db.session.commit()

        log_activity(current_user.id, 'VEHICLE_CREATED',
                     f'Veículo criado: {vehicle.placa} - {vehicle.modelo}',
                     request.remote_addr)

        flash(f'Veículo {vehicle.placa} cadastrado com sucesso!', 'success')
        return redirect(url_for('vehicles.index'))

    return render_template('vehicle_form.html', vehicle=None, editing=False)


@vehicles_bp.route('/<int:vehicle_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(vehicle_id):
    """Edição de veículo existente."""
    vehicle = Vehicle.query.get_or_404(vehicle_id)

    if request.method == 'POST':
        vehicle.placa = request.form.get('placa', vehicle.placa).strip().upper()
        vehicle.fabricante = request.form.get('fabricante', vehicle.fabricante).strip()
        vehicle.modelo = request.form.get('modelo', vehicle.modelo).strip()
        vehicle.ano = request.form.get('ano', vehicle.ano).strip()
        vehicle.versao_motor = request.form.get('versao_motor', '').strip()
        vehicle.cor = request.form.get('cor', '').strip()
        vehicle.chassi = request.form.get('chassi', '').strip()
        vehicle.renavam = request.form.get('renavam', '').strip()
        vehicle.km = request.form.get('km', '').strip()
        vehicle.em_nome_novakar = request.form.get('em_nome_novakar') == 'sim'
        vehicle.proprietario_nome = request.form.get('proprietario_nome', '').strip()
        vehicle.proprietario_telefone = request.form.get('proprietario_telefone', '').strip()
        vehicle.status = request.form.get('status', vehicle.status)
        vehicle.fluxo = request.form.get('fluxo', vehicle.fluxo)
        vehicle.data_chegada = request.form.get('data_chegada', '').strip()
        vehicle.trouxe_nome = request.form.get('trouxe_nome', '').strip()
        vehicle.trouxe_telefone = request.form.get('trouxe_telefone', '').strip()
        vehicle.numero_ficha = request.form.get('numero_ficha', '').strip()
        vehicle.motor_cadastrado_ok = request.form.get('motor_cadastrado_ok') == 'sim'
        vehicle.updated_at = datetime.utcnow()

        db.session.commit()

        log_activity(current_user.id, 'VEHICLE_UPDATED',
                     f'Veículo atualizado: {vehicle.placa} - {vehicle.modelo}',
                     request.remote_addr)

        flash(f'Veículo {vehicle.placa} atualizado!', 'success')
        return redirect(url_for('vehicles.index'))

    return render_template('vehicle_form.html', vehicle=vehicle, editing=True)


@vehicles_bp.route('/<int:vehicle_id>/history')
@login_required
def history(vehicle_id):
    """Ficha/histórico do veículo (estilo A4 para impressão)."""
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    observations = Observation.query.filter_by(vehicle_id=vehicle_id)\
        .order_by(Observation.created_at.desc()).all()
    return render_template('vehicle_history.html', vehicle=vehicle, observations=observations)


@vehicles_bp.route('/<int:vehicle_id>/observation', methods=['POST'])
@login_required
def add_observation(vehicle_id):
    """Adicionar observação a um veículo."""
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    texto = request.form.get('texto', '').strip()

    if not texto:
        flash('Digite uma observação.', 'error')
        return redirect(url_for('vehicles.history', vehicle_id=vehicle_id))

    obs = Observation(
        vehicle_id=vehicle_id,
        user_id=current_user.id,
        texto=texto
    )
    db.session.add(obs)
    db.session.commit()

    log_activity(current_user.id, 'OBSERVATION_ADDED',
                 f'Observação adicionada ao veículo {vehicle.placa}',
                 request.remote_addr)

    flash('Observação adicionada.', 'success')
    return redirect(url_for('vehicles.history', vehicle_id=vehicle_id))
