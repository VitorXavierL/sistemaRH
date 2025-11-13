from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from .models import Vaga, User, Ponto, Contracheque, Colaborador, Candidatura, Entrevista, Documentacao, Candidato, Gestor, Demissao, Treinamento
from . import db
from datetime import date, datetime

bp = Blueprint('hr', __name__, url_prefix='/rh')

@bp.route('/dashboard')
@login_required
def dashboard():
    """ Dashboard principal do Gestor de RH """
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    vagas = Vaga.query.all()
    
    demissoes_pendentes = Demissao.query.filter_by(
        status='Aprovado Gestor'
    ).all()
    
    treinamentos = Treinamento.query.all()
    
    return render_template('hr/dashboard.html', 
                           vagas=vagas, 
                           demissoes=demissoes_pendentes,
                           treinamentos=treinamentos) 


@bp.route('/publicar_vaga', methods=('GET', 'POST'))
@login_required
def publicar_vaga():
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))

    if request.method == 'POST':
        nova_vaga = Vaga(
            titulo=request.form['titulo'],
            descricao=request.form['descricao'],
            departamento=request.form['departamento'],
            status='Aberta',
            publicada_por_id=current_user.id
        )
        db.session.add(nova_vaga)
        db.session.commit()
        flash('Vaga publicada com sucesso!')
        return redirect(url_for('hr.dashboard'))

    return render_template('hr/publicar_vaga.html')

@bp.route('/relatorio_ponto')
@login_required
def relatorio_ponto():
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    registros_ponto = db.session.query(Ponto).join(Colaborador).order_by(
        Ponto.data.desc(), 
        Colaborador.nome
    ).all()
    
    return render_template('hr/relatorio_ponto.html', registros=registros_ponto)

@bp.route('/lancar_contracheque', methods=['GET', 'POST'])
@login_required
def lancar_contracheque():
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        novo_cc = Contracheque(
            data_pagamento=date.fromisoformat(request.form['data_pagamento']),
            mes_referencia=request.form['mes_referencia'],
            valor_bruto=request.form['valor_bruto'],
            valor_liquido=request.form['valor_liquido'],
            colaborador_id=request.form['colaborador_id']
        )
        db.session.add(novo_cc)
        db.session.commit()
        flash('Contracheque lançado com sucesso!')
        return redirect(url_for('hr.dashboard'))
    colaboradores = Colaborador.query.all()
    return render_template('hr/lancar_contracheque.html', colaboradores=colaboradores)

@bp.route('/vaga/<int:id_vaga>/candidatos')
@login_required
def ver_candidatos(id_vaga):
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    vaga = Vaga.query.get_or_404(id_vaga)

    candidaturas_vaga = vaga.candidatos 
    
    return render_template('hr/ver_candidatos.html', vaga=vaga, candidaturas=candidaturas_vaga)

@bp.route('/marcar_entrevista/<int:id_candidatura>', methods=['GET', 'POST'])
@login_required
def marcar_entrevista(id_candidatura):
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))

    candidatura = Candidatura.query.get_or_404(id_candidatura)

    if request.method == 'POST':

        
        data_entrevista = datetime.strptime(request.form['data'], '%Y-%m-%d').date()
        hora_entrevista = datetime.strptime(request.form['hora'], '%H:%M').time()
        
        nova_entrevista = Entrevista(
            data=data_entrevista,
            hora=hora_entrevista,
            status='Agendada',
            candidatura=candidatura
        )
        
        candidatura.status = 'Entrevista Marcada'
        
        db.session.add(nova_entrevista)
        db.session.commit()
        
        flash(f'Entrevista marcada para {candidatura.candidato.nome}.')
        return redirect(url_for('hr.ver_candidatos', id_vaga=candidatura.vaga_id))

    return render_template('hr/marcar_entrevista.html', candidatura=candidatura)

@bp.route('/aprovar_candidato/<int:id_candidatura>')
@login_required
def aprovar_candidato(id_candidatura):
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    candidatura = Candidatura.query.get_or_404(id_candidatura)

    candidatura.status = 'Aprovado - Pendente Documentação'
    db.session.commit()
    
    flash(f'{candidatura.candidato.nome} foi aprovado! Aguardando documentação.')
    return redirect(url_for('hr.ver_candidatos', id_vaga=candidatura.vaga_id))

@bp.route('/reprovar_candidato/<int:id_candidatura>')
@login_required
def reprovar_candidato(id_candidatura):
    """ Caso de Uso: Reprovar Candidato """
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    candidatura = Candidatura.query.get_or_404(id_candidatura)

    candidatura.status = 'Reprovado'
    db.session.commit()
    
    flash(f'{candidatura.candidato.nome} foi reprovado.')
    return redirect(url_for('hr.ver_candidatos', id_vaga=candidatura.vaga_id))

@bp.route('/revisar_documentos/<int:id_candidatura>')
@login_required
def revisar_documentos(id_candidatura):
    """ (GET) Mostra a tela final de aprovação """
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    candidatura = Candidatura.query.get_or_404(id_candidatura)
    
    documentos = Documentacao.query.filter_by(
        candidato_id=candidatura.candidato_id
    ).all()
    
    return render_template('hr/revisar_documentos.html', 
                           candidatura=candidatura, 
                           documentos=documentos)


@bp.route('/contratar_candidato/<int:id_candidatura>', methods=['POST'])
@login_required
def contratar_candidato(id_candidatura):
    """ (POST) O ato final: Converte Candidato em Colaborador """
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    candidatura = Candidatura.query.get_or_404(id_candidatura)
    candidato = candidatura.candidato
    vaga = candidatura.vaga
    
    candidatura.status = 'Contratado'
    
    vaga.status = 'Fechada'
    
    candidato.user.role = 'colaborador'
    
    gestor_chefe = Gestor.query.get(1) 
    
    novo_colaborador = Colaborador(
        nome=candidato.nome,
        departamento=vaga.departamento,
        user=candidato.user, 
        gestor=gestor_chefe
    )
    db.session.add(novo_colaborador)
    
    db.session.commit()
    
    flash(f'{candidato.nome} foi contratado com sucesso e agora é um Colaborador!')
    return redirect(url_for('hr.dashboard'))

@bp.route('/processar_desligamento/<int:id_demissao>')
@login_required
def processar_desligamento(id_demissao):
    """ (Final) RH processa a demissão e desativa a conta """
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
        
    demissao = Demissao.query.get_or_404(id_demissao)
    
    demissao.status = 'Processado'
    
    colaborador = demissao.colaborador
    if colaborador and colaborador.user:
        colaborador.user.role = 'inativo'
        flash(f'Conta do usuário {colaborador.user.email} foi desativada.')

    db.session.commit()
    flash(f'Desligamento de {colaborador.nome} processado com sucesso.')
    return redirect(url_for('hr.dashboard'))

@bp.route('/cadastrar_treinamento', methods=['GET', 'POST'])
@login_required
def cadastrar_treinamento():
    """ (Extra) Cadastrar novo treinamento """
    if current_user.role != 'rh':
        flash('Acesso não autorizado.')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        novo_treinamento = Treinamento(
            titulo=request.form['titulo'],
            descricao=request.form['descricao'],
            data_inicio=date.fromisoformat(request.form['data_inicio'])
        )
        db.session.add(novo_treinamento)
        db.session.commit()
        flash('Treinamento cadastrado com sucesso!')
        return redirect(url_for('hr.dashboard'))

    return render_template('hr/cadastrar_treinamento.html')