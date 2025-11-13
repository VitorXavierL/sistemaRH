from . import db
from flask_login import UserMixin
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, Double, Date, Time, ForeignKey

class User(UserMixin, db.Model):
    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(150), nullable=False)
    role = Column(String(20), nullable=False) # 'candidato', 'colaborador', 'gestor', 'rh', 'inativo'

class Candidatura(db.Model):
    __tablename__ = 'candidatura'
    id = Column(Integer, primary_key=True)
    candidato_id = Column(Integer, ForeignKey('candidato.idCandidato'))
    vaga_id = Column(Integer, ForeignKey('vaga.idVaga'))
    status = Column(String(50), default='Aplicado')
    candidato = relationship('Candidato', back_populates='candidaturas')
    vaga = relationship('Vaga', back_populates='candidatos')
    entrevistas = relationship('Entrevista', back_populates='candidatura')

class Candidato(db.Model):
    idCandidato = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(100), unique=True)
    curriculo = Column(String(500))
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship('User', backref='candidato_profile', uselist=False)
    candidaturas = relationship('Candidatura', back_populates='candidato')
    documentos = relationship('Documentacao', back_populates='candidato')

class Colaborador(db.Model):
    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    departamento = Column(String(50))
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship('User', backref='colaborador_profile', uselist=False)
    gestor_id = Column(Integer, ForeignKey('gestor.id'))
    gestor = relationship('Gestor', back_populates='colaboradores')
    ferias_solicitadas = relationship('Ferias', back_populates='colaborador')
    avaliacoes = relationship('AvaliacaoDesempenho', back_populates='colaborador')
    contracheques = relationship('Contracheque', back_populates='colaborador')
    demissao = relationship('Demissao', back_populates='colaborador', uselist=False)
    treinamentos_inscritos = relationship('InscricaoTreinamento', back_populates='colaborador')
    
class Gestor(db.Model):
    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship('User', backref='gestor_profile', uselist=False)
    colaboradores = relationship('Colaborador', back_populates='gestor')
    ferias_para_aprovar = relationship('Ferias', back_populates='gestor_aprovador')
    avaliacoes_feitas = relationship('AvaliacaoDesempenho', back_populates='gestor')
    demissoes_para_aprovar = relationship('Demissao', back_populates='gestor_aprovador')
class Ferias(db.Model):
    idFerias = Column(Integer, primary_key=True)
    dataInicio = Column(Date, nullable=False)
    dataFim = Column(Date, nullable=False)
    status = Column(String(20), default='Solicitado')
    colaborador_id = Column(Integer, ForeignKey('colaborador.id'))
    colaborador = relationship('Colaborador', back_populates='ferias_solicitadas')
    gestor_id = Column(Integer, ForeignKey('gestor.id'))
    gestor_aprovador = relationship('Gestor', back_populates='ferias_para_aprovar')

class Vaga(db.Model):
    idVaga = Column(Integer, primary_key=True)
    titulo = Column(String(100), nullable=False)
    descricao = Column(String(1000), nullable=False)
    departamento = Column(String(50))
    status = Column(String(20), default='Aberta')
    publicada_por_id = Column(Integer, ForeignKey('user.id'))
    publicada_por = relationship('User')
    candidatos = relationship('Candidatura', back_populates='vaga')

class Ponto(db.Model):
    __tablename__ = 'ponto'
    idPonto = Column(Integer, primary_key=True)
    data = Column(Date, nullable=False)
    horaEntrada = Column(Time, nullable=True)
    horaSaida = Column(Time, nullable=True)
    colaborador_id = Column(Integer, ForeignKey('colaborador.id'))
    colaborador = relationship('Colaborador', backref='pontos')

class AvaliacaoDesempenho(db.Model):
    __tablename__ = 'avaliacao'
    id = Column(Integer, primary_key=True)
    data = Column(Date, nullable=False)
    nota = Column(Integer, nullable=False)
    comentarios = Column(String(1000))
    colaborador_id = Column(Integer, ForeignKey('colaborador.id'))
    colaborador = relationship('Colaborador', back_populates='avaliacoes')
    gestor_id = Column(Integer, ForeignKey('gestor.id'))
    gestor = relationship('Gestor', back_populates='avaliacoes_feitas')

class Contracheque(db.Model):
    __tablename__ = 'contracheque'
    id = Column(Integer, primary_key=True)
    data_pagamento = Column(Date, nullable=False)
    mes_referencia = Column(String(20), nullable=False)
    valor_bruto = Column(Double, nullable=False)
    valor_liquido = Column(Double, nullable=False)
    link_pdf = Column(String(255), nullable=True) 
    colaborador_id = Column(Integer, ForeignKey('colaborador.id'))
    colaborador = relationship('Colaborador', back_populates='contracheques')

class Entrevista(db.Model):
    __tablename__ = 'entrevista'
    idEntrevista = Column(Integer, primary_key=True)
    data = Column(Date, nullable=False)
    hora = Column(Time, nullable=False)
    status = Column(String(50), default='Agendada')
    candidatura_id = Column(Integer, ForeignKey('candidatura.id'))
    candidatura = relationship('Candidatura', back_populates='entrevistas')

class Documentacao(db.Model):
    __tablename__ = 'documentacao'
    idDocumento = Column(Integer, primary_key=True)
    tipo = Column(String(50), nullable=False) 
    arquivo = Column(String(255)) 
    status = Column(String(50), default='Enviado') 
    candidato_id = Column(Integer, ForeignKey('candidato.idCandidato'))
    candidato = relationship('Candidato', back_populates='documentos')

class Demissao(db.Model):
    __tablename__ = 'demissao'
    id = Column(Integer, primary_key=True)
    data_solicitacao = Column(Date, nullable=False)
    motivo = Column(String(1000))
    status = Column(String(50), default='Solicitado') 
    colaborador_id = Column(Integer, ForeignKey('colaborador.id'), unique=True) 
    colaborador = relationship('Colaborador', back_populates='demissao')
    gestor_id = Column(Integer, ForeignKey('gestor.id'))
    gestor_aprovador = relationship('Gestor', back_populates='demissoes_para_aprovar')

class Treinamento(db.Model):
    __tablename__ = 'treinamento'
    id = Column(Integer, primary_key=True)
    titulo = Column(String(100), nullable=False)
    descricao = Column(String(1000))
    data_inicio = Column(Date, nullable=False)
    
    inscritos = relationship('InscricaoTreinamento', back_populates='treinamento')

class InscricaoTreinamento(db.Model):
    __tablename__ = 'inscricao_treinamento'
    id = Column(Integer, primary_key=True)
    colaborador_id = Column(Integer, ForeignKey('colaborador.id'))
    treinamento_id = Column(Integer, ForeignKey('treinamento.id'))
    status = Column(String(50), default='Inscrito') # Inscrito, Concluído
    
    colaborador = relationship('Colaborador', back_populates='treinamentos_inscritos')
    treinamento = relationship('Treinamento', back_populates='inscritos')