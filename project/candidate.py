from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Candidato, Vaga, Candidatura, Documentacao
from . import db
from flask import request
bp = Blueprint('candidate', __name__, url_prefix='/candidato')

@bp.route('/status')
@login_required
def status():
    """ Caso de Uso: Acompanhar candidaturas """
    if current_user.role != 'candidato':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))

    candidato = Candidato.query.filter_by(user_id=current_user.id).first_or_404()
    minhas_candidaturas = candidato.candidaturas 
    
    return render_template('candidate/status.html', candidato=candidato, candidaturas=minhas_candidaturas)

@bp.route('/vagas')
def ver_vagas():
    """ Caso de Uso: Consultar Vagas (Candidato) """
    vagas_abertas = Vaga.query.filter_by(status='Aberta').all()
    return render_template('candidate/ver_vagas.html', vagas=vagas_abertas)

@bp.route('/aplicar/<int:id_vaga>')
@login_required
def aplicar_vaga(id_vaga):
    """ Caso de Uso: Candidatar-se a uma Vaga """
    if current_user.role != 'candidato':
        flash('Você precisa estar logado como candidato para aplicar.')
        return redirect(url_for('auth.login'))
        
    candidato = Candidato.query.filter_by(user_id=current_user.id).first_or_404()
    vaga = Vaga.query.get_or_404(id_vaga)
    ja_aplicou = Candidatura.query.filter_by(
        candidato_id=candidato.idCandidato,
        vaga_id=vaga.idVaga
    ).first()
    
    if ja_aplicou:
        flash('Você já se candidatou para esta vaga.')
    else:
        nova_candidatura = Candidatura(
            candidato=candidato,
            vaga=vaga,
            status='Aplicado'
        )
        db.session.add(nova_candidatura)
        db.session.commit()
        flash(f'Candidatura para a vaga "{vaga.titulo}" enviada com sucesso!')

    return redirect(url_for('candidate.status'))

@bp.route('/enviar_documentos/<int:id_candidatura>', methods=['GET', 'POST'])
@login_required
def enviar_documentos(id_candidatura):
    """ Caso de Uso: Enviar Documentação """
    if current_user.role != 'candidato':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    candidato = Candidato.query.filter_by(user_id=current_user.id).first_or_404()
    candidatura = Candidatura.query.get_or_404(id_candidatura)

    if candidatura.candidato_id != candidato.idCandidato:
        flash('Acesso não autorizado.')
        return redirect(url_for('candidate.status'))

    if request.method == 'POST':
        novo_doc = Documentacao(
            tipo=request.form['tipo'],
            arquivo=request.form['arquivo'], 
            status='Enviado',
            candidato=candidato
        )
        db.session.add(novo_doc)
        
        candidatura.status = 'Documentação em Análise'
        db.session.commit()
        
        flash(f'Documento "{request.form["tipo"]}" enviado com sucesso!')
        return redirect(url_for('candidate.enviar_documentos', id_candidatura=id_candidatura))
    
    documentos_enviados = candidato.documentos
    
    return render_template('candidate/enviar_documentos.html', 
                           candidatura=candidatura, 
                           documentos=documentos_enviados)