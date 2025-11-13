from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from .models import Colaborador, Ferias,Ponto, AvaliacaoDesempenho, Contracheque, Demissao, Treinamento, InscricaoTreinamento
from . import db
from datetime import date, datetime

bp = Blueprint('employee', __name__, url_prefix='/colaborador')

@bp.route('/dashboard', methods=('GET', 'POST'))
@login_required
def dashboard():
    """ Caso de Uso: Solicitar Férias """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))

    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        data_inicio = datetime.strptime(request.form['dataInicio'], '%Y-%m-%d').date()
        data_fim = datetime.strptime(request.form['dataFim'], '%Y-%m-%d').date()
        
        nova_solicitacao = Ferias(
            dataInicio=data_inicio,
            dataFim=data_fim,
            status='Solicitado',
            colaborador=colaborador,
            gestor_aprovador=colaborador.gestor
        )
        
        db.session.add(nova_solicitacao)
        db.session.commit()
        flash('Solicitação de férias enviada para aprovação!')
        return redirect(url_for('employee.dashboard'))

    solicitacoes = Ferias.query.filter_by(colaborador_id=colaborador.id).all()
    hoje = date.today()
    ponto_hoje = Ponto.query.filter_by(
        colaborador_id=colaborador.id, 
        data=hoje
    ).first()
    return render_template('employee/dashboard.html', colaborador=colaborador, solicitacoes=solicitacoes, ponto_hoje=ponto_hoje)

@bp.route('/bater_ponto', methods=['POST'])
@login_required
def bater_ponto():
    """ Caso de Uso: Bater Ponto """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))

    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()
    hoje = date.today()
    agora = datetime.now().time()

    ponto_hoje = Ponto.query.filter_by(
        colaborador_id=colaborador.id, 
        data=hoje
    ).first()

    if not ponto_hoje:
        novo_ponto = Ponto(
            data=hoje,
            horaEntrada=agora,
            colaborador_id=colaborador.id
        )
        db.session.add(novo_ponto)
        flash(f'Entrada registrada às {agora.strftime("%H:%M")}. Bom trabalho!')
    
    elif ponto_hoje and not ponto_hoje.horaSaida:
        ponto_hoje.horaSaida = agora
        flash(f'Saída registrada às {agora.strftime("%H:%M")}. Bom descanso!')
    
    else:
        flash('Você já registrou sua entrada e saída por hoje.')

    db.session.commit()
    return redirect(url_for('employee.dashboard'))


@bp.route('/meu_ponto')
@login_required
def meu_ponto():
    """ Caso de Uso: Consultar Ponto """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()

    historico_ponto = Ponto.query.filter_by(
        colaborador_id=colaborador.id
    ).order_by(Ponto.data.desc()).all()
    
    return render_template('employee/meu_ponto.html', historico=historico_ponto, colaborador=colaborador)

@bp.route('/minhas_avaliacoes')
@login_required
def minhas_avaliacoes():
    """ Caso de Uso: Consultar Avaliação """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()
    historico_avaliacoes = AvaliacaoDesempenho.query.filter_by(
        colaborador_id=colaborador.id
    ).order_by(AvaliacaoDesempenho.data.desc()).all()
    
    return render_template('employee/minhas_avaliacoes.html', historico=historico_avaliacoes)

@bp.route('/meus_contracheques')
@login_required
def meus_contracheques():
    """ Caso de Uso: Consultar Contracheque """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()
    historico_cc = Contracheque.query.filter_by(
        colaborador_id=colaborador.id
    ).order_by(Contracheque.data_pagamento.desc()).all()
    
    return render_template('employee/meus_contracheques.html', historico=historico_cc)

@bp.route('/pedir_demissao', methods=['GET', 'POST'])
@login_required
def pedir_demissao():
    """ Caso de Uso: Pedir Demissão """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()
    

    if colaborador.demissao:
        flash('Você já tem um pedido de demissão em andamento.')
        return redirect(url_for('employee.dashboard'))

    if request.method == 'POST':
        novo_pedido = Demissao(
            data_solicitacao=date.today(),
            motivo=request.form['motivo'],
            status='Solicitado',
            colaborador=colaborador,
            gestor_aprovador=colaborador.gestor
        )
        db.session.add(novo_pedido)
        db.session.commit()
        flash('Seu pedido de demissão foi enviado ao seu gestor.')
        return redirect(url_for('employee.dashboard'))
    return render_template('employee/pedir_demissao.html', colaborador=colaborador)

@bp.route('/treinamentos')
@login_required
def ver_treinamentos():
    """ Caso de Uso: Participar de Treinamentos (Ver) """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()
    
    ids_inscritos = [insc.treinamento_id for insc in colaborador.treinamentos_inscritos]
    
    disponiveis = Treinamento.query.filter(
        Treinamento.id.notin_(ids_inscritos)
    ).all()
    
    return render_template('employee/treinamentos.html', 
                           disponiveis=disponiveis, 
                           inscritos=colaborador.treinamentos_inscritos)

@bp.route('/inscrever_treinamento/<int:id_treinamento>')
@login_required
def inscrever_treinamento(id_treinamento):
    """ Caso de Uso: Participar de Treinamentos (Inscrever) """
    if current_user.role != 'colaborador':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    colaborador = Colaborador.query.filter_by(user_id=current_user.id).first_or_404()
    treinamento = Treinamento.query.get_or_404(id_treinamento)
    
    nova_inscricao = InscricaoTreinamento(
        colaborador=colaborador,
        treinamento=treinamento,
        status='Inscrito'
    )
    db.session.add(nova_inscricao)
    db.session.commit()
    
    flash(f'Inscrição no treinamento "{treinamento.titulo}" realizada!')
    return redirect(url_for('employee.ver_treinamentos'))