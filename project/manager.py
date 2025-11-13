from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from .models import Gestor, Ferias, Colaborador, AvaliacaoDesempenho, Demissao
from . import db
from datetime import date

bp = Blueprint('manager', __name__, url_prefix='/gestor')

@bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'gestor':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    gestor = Gestor.query.filter_by(user_id=current_user.id).first_or_404()
    pendentes_ferias = Ferias.query.filter_by(
        gestor_id=gestor.id, 
        status='Solicitado'
    ).all()
    colaboradores_gerenciados = gestor.colaboradores
    pendentes_demissao = Demissao.query.filter_by(
        gestor_id=gestor.id,
        status='Solicitado'
    ).all()
    
    return render_template('manager/dashboard.html', 
                           gestor=gestor, 
                           pendentes=pendentes_ferias, 
                           colaboradores=colaboradores_gerenciados,
                           demissoes=pendentes_demissao) 
@bp.route('/aprovar_ferias/<int:id>')
@login_required
def aprovar_ferias(id):
    ferias = Ferias.query.get_or_404(id)
    if ferias.gestor_aprovador.user_id != current_user.id:
        flash('Acesso não autorizado.')
        return redirect(url_for('manager.dashboard'))
        
    ferias.status = 'Aprovado'
    db.session.commit()
    flash('Férias aprovadas!')
    return redirect(url_for('manager.dashboard'))

@bp.route('/reprovar_ferias/<int:id>')
@login_required
def reprovar_ferias(id):
    ferias = Ferias.query.get_or_404(id)
    if ferias.gestor_aprovador.user_id != current_user.id:
        flash('Acesso não autorizado.')
        return redirect(url_for('manager.dashboard'))

    ferias.status = 'Reprovado'
    db.session.commit()
    flash('Férias reprovadas.')
    return redirect(url_for('manager.dashboard'))

@bp.route('/avaliar/<int:id>', methods=['GET', 'POST'])
@login_required
def avaliar_colaborador(id):
    """ Caso de Uso: Avaliar Desempenho """
    if current_user.role != 'gestor':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    gestor = Gestor.query.filter_by(user_id=current_user.id).first_or_404()
    colaborador = Colaborador.query.get_or_404(id)

    if colaborador.gestor_id != gestor.id:
        flash('Você não é o gestor deste colaborador.')
        return redirect(url_for('manager.dashboard'))

    if request.method == 'POST':
        nova_avaliacao = AvaliacaoDesempenho(
            data=date.today(),
            nota=request.form['nota'],
            comentarios=request.form['comentarios'],
            colaborador=colaborador,
            gestor=gestor
        )
        db.session.add(nova_avaliacao)
        db.session.commit()
        flash(f'Avaliação de {colaborador.nome} registrada com sucesso!')
        return redirect(url_for('manager.dashboard'))
    return render_template('manager/avaliar_colaborador.html', colaborador=colaborador)

@bp.route('/autorizar_demissao/<int:id_demissao>')
@login_required
def autorizar_demissao(id_demissao):
    """ Caso de Uso: Autorizar Documentação Demissão (Dar ciência) """
    if current_user.role != 'gestor':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    demissao = Demissao.query.get_or_404(id_demissao)
    
    gestor_logado = Gestor.query.filter_by(user_id=current_user.id).first()
    if not gestor_logado or demissao.gestor_id != gestor_logado.id:
        flash('Acesso não autorizado.')
        return redirect(url_for('manager.dashboard'))
        
    demissao.status = 'Aprovado Gestor' 
    db.session.commit()
    flash(f'Ciência do pedido de demissão de {demissao.colaborador.nome} registrada. O RH dará continuidade.')
    return redirect(url_for('manager.dashboard'))