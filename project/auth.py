from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from .models import User, Candidato, Colaborador, Gestor
from . import db

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        password = request.form['password']
        curriculo = request.form['curriculo']
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Este email já está cadastrado.')
            return redirect(url_for('auth.register'))
        
        current_role = 'candidato'

        new_user = User(
            email=email,
            password_hash=generate_password_hash(password, method='pbkdf2:sha256'),
            role=current_role
        )
        db.session.add(new_user)
        
        if current_role == 'candidato':
            new_profile = Candidato(nome=nome, email=email, curriculo=curriculo, user=new_user)
            db.session.add(new_profile)
        
        elif current_role == 'gestor':
            new_profile = Gestor(nome=nome, user=new_user)
            db.session.add(new_profile)
        
        elif current_role == 'colaborador':
            gestor_chefe = Gestor.query.get(1)
            new_profile = Colaborador(nome=nome, departamento="Vendas", user=new_user, gestor=gestor_chefe)
            db.session.add(new_profile)
            if not gestor_chefe:
                flash('AVISO: Colaborador criado sem gestor. Crie o gestor (ID 1) primeiro.')
        
        elif current_role == 'rh':
            pass
        
        db.session.commit()
        login_user(new_user)
        
        if new_user.role == 'candidato':
            return redirect(url_for('candidate.status'))
        if new_user.role == 'colaborador':
            return redirect(url_for('employee.dashboard'))
        if new_user.role == 'gestor':
            return redirect(url_for('manager.dashboard'))
        if new_user.role == 'rh':
            return redirect(url_for('hr.dashboard'))

    return render_template('auth/register.html')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            flash('Email ou senha inválidos.')
            return redirect(url_for('auth.login'))

        if user.role == 'inativo':
            flash('Esta conta foi desativada.')
            return redirect(url_for('auth.login'))
     
            
        login_user(user, remember=True)
        
        
        if user.role == 'candidato':
            return redirect(url_for('candidate.status'))
        if user.role == 'colaborador':
            return redirect(url_for('employee.dashboard'))
        if user.role == 'gestor':
            return redirect(url_for('manager.dashboard'))
        if user.role == 'rh':
            return redirect(url_for('hr.dashboard'))
        
        return redirect(url_for('index'))

    return render_template('auth/login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))