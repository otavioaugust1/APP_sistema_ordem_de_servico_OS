from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = 'a3f7c92e1d084b56e9f2317c8a04d6b75e291c3a8d4f6e0b1c2d3e4f5a6b7c8d'  # Chave única e fixa para este app
app.config['SECRET_KEY'] = app.secret_key
app.config['SESSION_COOKIE_NAME'] = 'sessao_os_app'  # Cookie exclusivo deste app
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///os_dev.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Faça login para acessar o sistema.'
login_manager.login_message_category = 'info'

# ──────────────── MODELS ────────────────

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='dev')  # admin / dev / viewer
    avatar_color = db.Column(db.String(7), default='#4A90D9')
    font_size = db.Column(db.Integer, default=14)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    tasks = db.relationship('Task', foreign_keys='Task.responsible_id', backref='responsible', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def initials(self):
        parts = self.name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.name[:2].upper()


class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    os_number = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    status = db.Column(db.String(30), default='backlog')
    # backlog | em_andamento | revisao | concluido | cancelado
    priority = db.Column(db.String(20), default='media')
    # baixa | media | alta | urgente
    category = db.Column(db.String(50), default='desenvolvimento')
    responsible_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_by = db.relationship('User', foreign_keys=[created_by_id])
    deadline = db.Column(db.Date, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    comments = db.relationship('Comment', backref='task', lazy=True, cascade='all, delete-orphan')

    @property
    def is_overdue(self):
        if self.deadline and self.status not in ('concluido', 'cancelado'):
            return self.deadline < date.today()
        return False

    @property
    def days_remaining(self):
        if self.deadline:
            delta = self.deadline - date.today()
            return delta.days
        return None

    @property
    def status_label(self):
        labels = {
            'backlog': 'Backlog',
            'em_andamento': 'Em Andamento',
            'revisao': 'Revisão',
            'concluido': 'Concluído',
            'cancelado': 'Cancelado'
        }
        return labels.get(self.status, self.status)

    @property
    def priority_label(self):
        labels = {'baixa': 'Baixa', 'media': 'Média', 'alta': 'Alta', 'urgente': 'Urgente'}
        return labels.get(self.priority, self.priority)

    @property
    def work_time_days(self):
        """Dias entre criação e conclusão/cancelamento (ou hoje se ainda aberta)."""
        end = None
        if self.status == 'concluido' and self.completed_at:
            end = self.completed_at.date()
        elif self.status == 'cancelado' and self.cancelled_at:
            end = self.cancelled_at.date()
        elif self.status in ('em_andamento', 'revisao'):
            end = date.today()
        if end:
            return (end - self.created_at.date()).days
        return None


class Comment(db.Model):
    __tablename__ = 'comments'
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User')
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ──────────────── DECORATORS ────────────────

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Acesso restrito a administradores.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated

# ──────────────── HELPERS ────────────────

def generate_os_number():
    today = date.today()
    prefix = f"OS-{today.strftime('%Y%m')}-"
    last = Task.query.filter(Task.os_number.like(f"{prefix}%")).order_by(Task.id.desc()).first()
    if last:
        seq = int(last.os_number.split('-')[-1]) + 1
    else:
        seq = 1
    return f"{prefix}{seq:04d}"

# ──────────────── CONTEXT PROCESSOR ────────────────

@app.context_processor
def inject_alerts():
    alerts = []
    if current_user.is_authenticated:
        today = date.today()
        overdue = Task.query.filter(
            Task.deadline < today,
            Task.status.notin_(['concluido', 'cancelado'])
        ).count()
        due_soon = Task.query.filter(
            Task.deadline >= today,
            Task.deadline <= today + timedelta(days=2),
            Task.status.notin_(['concluido', 'cancelado'])
        ).count()
        alerts = {'overdue': overdue, 'due_soon': due_soon}
    return dict(alerts=alerts)

# ──────────────── AUTH ROUTES ────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username, active=True).first()
        if user and user.check_password(password):
            login_user(user, remember=request.form.get('remember'))
            flash(f'Bem-vindo, {user.name}!', 'success')
            return redirect(request.args.get('next') or url_for('dashboard'))
        flash('Usuário ou senha inválidos.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sessão encerrada.', 'info')
    return redirect(url_for('login'))

# ──────────────── DASHBOARD ────────────────

@app.route('/')
@login_required
def dashboard():
    today = date.today()
    total = Task.query.filter(Task.status != 'cancelado').count()
    concluidas = Task.query.filter_by(status='concluido').count()
    em_andamento = Task.query.filter_by(status='em_andamento').count()
    atrasadas = Task.query.filter(
        Task.deadline < today,
        Task.status.notin_(['concluido', 'cancelado'])
    ).count()

    # Tasks vencendo em breve (próximos 3 dias)
    alertas = Task.query.filter(
        Task.deadline >= today,
        Task.deadline <= today + timedelta(days=3),
        Task.status.notin_(['concluido', 'cancelado'])
    ).order_by(Task.deadline).all()

    # Tarefas atrasadas
    overdue_tasks = Task.query.filter(
        Task.deadline < today,
        Task.status.notin_(['concluido', 'cancelado'])
    ).order_by(Task.deadline).limit(5).all()

    # Recentes
    recentes = Task.query.filter(Task.status != 'cancelado').order_by(Task.updated_at.desc()).limit(8).all()

    # Por responsável
    users = User.query.filter_by(active=True).all()
    user_stats = []
    for u in users:
        count = Task.query.filter_by(responsible_id=u.id, status='em_andamento').count()
        user_stats.append({'user': u, 'count': count})
    user_stats.sort(key=lambda x: x['count'], reverse=True)

    # Distribuição por status
    status_counts = {
        'backlog': Task.query.filter_by(status='backlog').count(),
        'em_andamento': Task.query.filter_by(status='em_andamento').count(),
        'revisao': Task.query.filter_by(status='revisao').count(),
        'concluido': Task.query.filter_by(status='concluido').count(),
    }

    return render_template('dashboard.html',
        total=total, concluidas=concluidas,
        em_andamento=em_andamento, atrasadas=atrasadas,
        alertas=alertas, overdue_tasks=overdue_tasks,
        recentes=recentes, user_stats=user_stats,
        status_counts=status_counts, today=today
    )

# ──────────────── KANBAN ────────────────

@app.route('/kanban')
@login_required
def kanban():
    cols = {
        'backlog': Task.query.filter_by(status='backlog').order_by(Task.priority.desc(), Task.deadline).all(),
        'em_andamento': Task.query.filter_by(status='em_andamento').order_by(Task.deadline).all(),
        'revisao': Task.query.filter_by(status='revisao').order_by(Task.deadline).all(),
        'concluido': Task.query.filter_by(status='concluido').order_by(Task.completed_at.desc()).limit(10).all(),
    }
    return render_template('kanban.html', cols=cols, today=date.today())

@app.route('/task/<int:task_id>/status', methods=['POST'])
@login_required
def update_status(task_id):
    task = Task.query.get_or_404(task_id)
    new_status = request.json.get('status')
    valid = ['backlog', 'em_andamento', 'revisao', 'concluido', 'cancelado']
    if new_status in valid:
        task.status = new_status
        if new_status == 'concluido' and not task.completed_at:
            task.completed_at = datetime.utcnow()
        elif new_status == 'cancelado' and not task.cancelled_at:
            task.cancelled_at = datetime.utcnow()
        task.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'ok': True})
    return jsonify({'ok': False}), 400

@app.route('/task/<int:task_id>/cancel', methods=['POST'])
@login_required
def task_cancel(task_id):
    task = Task.query.get_or_404(task_id)
    task.status = 'cancelado'
    task.cancelled_at = datetime.utcnow()
    task.updated_at = datetime.utcnow()
    db.session.commit()
    flash(f'OS {task.os_number} cancelada.', 'info')
    return redirect(url_for('tasks'))

# ──────────────── TASKS CRUD ────────────────

@app.route('/tasks')
@login_required
def tasks():
    q = request.args.get('q', '')
    status_f = request.args.get('status', '')
    priority_f = request.args.get('priority', '')
    resp_f = request.args.get('responsible', '')

    query = Task.query
    if q:
        query = query.filter(
            db.or_(Task.title.ilike(f'%{q}%'), Task.os_number.ilike(f'%{q}%'))
        )
    if status_f:
        query = query.filter_by(status=status_f)
    if priority_f:
        query = query.filter_by(priority=priority_f)
    if resp_f:
        query = query.filter_by(responsible_id=int(resp_f))

    tasks_list = query.order_by(Task.created_at.desc()).all()
    users = User.query.filter_by(active=True).all()
    return render_template('tasks.html', tasks=tasks_list, users=users,
                           q=q, status_f=status_f, priority_f=priority_f,
                           resp_f=resp_f, today=date.today())

@app.route('/task/new', methods=['GET', 'POST'])
@login_required
def task_new():
    users = User.query.filter_by(active=True).all()
    if request.method == 'POST':
        deadline_str = request.form.get('deadline')
        deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date() if deadline_str else None
        resp_id = request.form.get('responsible_id')
        task = Task(
            os_number=generate_os_number(),
            title=request.form['title'],
            description=request.form.get('description', ''),
            status=request.form.get('status', 'backlog'),
            priority=request.form.get('priority', 'media'),
            category=request.form.get('category', 'desenvolvimento'),
            responsible_id=int(resp_id) if resp_id else None,
            created_by_id=current_user.id,
            deadline=deadline,
        )
        db.session.add(task)
        db.session.commit()
        flash(f'OS {task.os_number} criada com sucesso!', 'success')
        return redirect(url_for('task_detail', task_id=task.id))
    return render_template('task_form.html', task=None, users=users, today=date.today())

@app.route('/task/<int:task_id>')
@login_required
def task_detail(task_id):
    task = Task.query.get_or_404(task_id)
    users = User.query.filter_by(active=True).all()
    return render_template('task_detail.html', task=task, users=users, today=date.today())

@app.route('/task/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def task_edit(task_id):
    task = Task.query.get_or_404(task_id)
    users = User.query.filter_by(active=True).all()
    if request.method == 'POST':
        deadline_str = request.form.get('deadline')
        deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date() if deadline_str else None
        resp_id = request.form.get('responsible_id')
        task.title = request.form['title']
        task.description = request.form.get('description', '')
        task.status = request.form.get('status', task.status)
        task.priority = request.form.get('priority', task.priority)
        task.category = request.form.get('category', task.category)
        task.responsible_id = int(resp_id) if resp_id else None
        task.deadline = deadline
        task.updated_at = datetime.utcnow()
        if task.status == 'concluido' and not task.completed_at:
            task.completed_at = datetime.utcnow()
        db.session.commit()
        flash('OS atualizada com sucesso!', 'success')
        return redirect(url_for('task_detail', task_id=task.id))
    return render_template('task_form.html', task=task, users=users, today=date.today())

@app.route('/task/<int:task_id>/delete', methods=['POST'])
@login_required
@admin_required
def task_delete(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash('OS removida.', 'info')
    return redirect(url_for('tasks'))

@app.route('/task/<int:task_id>/comment', methods=['POST'])
@login_required
def add_comment(task_id):
    task = Task.query.get_or_404(task_id)
    content = request.form.get('content', '').strip()
    if content:
        c = Comment(task_id=task_id, user_id=current_user.id, content=content)
        db.session.add(c)
        db.session.commit()
        flash('Comentário adicionado.', 'success')
    return redirect(url_for('task_detail', task_id=task_id))

# ──────────────── USERS ────────────────

@app.route('/usuarios')
@login_required
@admin_required
def usuarios():
    users = User.query.order_by(User.name).all()
    return render_template('usuarios.html', users=users)

@app.route('/usuario/novo', methods=['GET', 'POST'])
@login_required
@admin_required
def usuario_novo():
    if request.method == 'POST':
        u = User(
            name=request.form['name'],
            email=request.form['email'],
            username=request.form['username'],
            role=request.form.get('role', 'dev'),
            avatar_color=request.form.get('avatar_color', '#4A90D9'),
        )
        u.set_password(request.form['password'])
        db.session.add(u)
        try:
            db.session.commit()
            flash(f'Usuário {u.username} criado.', 'success')
        except Exception:
            db.session.rollback()
            flash('Usuário ou e-mail já existe.', 'error')
        return redirect(url_for('usuarios'))
    return render_template('usuario_form.html', user=None)

@app.route('/usuario/<int:user_id>/reset_senha', methods=['POST'])
@login_required
@admin_required
def usuario_reset_senha(user_id):
    u = User.query.get_or_404(user_id)
    if u.id == current_user.id:
        flash('Você não pode resetar sua própria senha por aqui.', 'error')
    else:
        nova_senha = f"{u.username}@2024"
        u.set_password(nova_senha)
        db.session.commit()
        flash(f'Senha de {u.username} resetada para o padrão ({nova_senha}).', 'info')
    return redirect(url_for('usuarios'))

@app.route('/usuario/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def usuario_toggle(user_id):
    u = User.query.get_or_404(user_id)
    if u.id == current_user.id:
        flash('Você não pode desativar a si mesmo.', 'error')
    else:
        u.active = not u.active
        db.session.commit()
        flash(f'Usuário {"ativado" if u.active else "desativado"}.', 'info')
    return redirect(url_for('usuarios'))

# ──────────────── CONFIGURAÇÕES DO USUÁRIO ────────────────

@app.route('/configuracoes', methods=['GET', 'POST'])
@login_required
def configuracoes():
    user = current_user
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'perfil':
            new_name = request.form.get('name', '').strip()
            new_email = request.form.get('email', '').strip()
            new_color = request.form.get('avatar_color', '#4A90D9').strip()
            new_font = request.form.get('font_size', '14')

            if not new_name or not new_email:
                flash('Nome e e-mail são obrigatórios.', 'error')
                return redirect(url_for('configuracoes'))

            # Verifica e-mail duplicado (exceto o próprio usuário)
            existing = User.query.filter(User.email == new_email, User.id != user.id).first()
            if existing:
                flash('Este e-mail já está sendo usado por outro usuário.', 'error')
                return redirect(url_for('configuracoes'))

            try:
                font_int = max(10, min(24, int(new_font)))
            except ValueError:
                font_int = 14

            user.name = new_name
            user.email = new_email
            user.avatar_color = new_color if new_color.startswith('#') and len(new_color) == 7 else '#4A90D9'
            user.font_size = font_int
            db.session.commit()
            flash('Perfil atualizado com sucesso!', 'success')

        elif action == 'senha':
            senha_atual = request.form.get('senha_atual', '')
            nova_senha = request.form.get('nova_senha', '')
            confirmar = request.form.get('confirmar_senha', '')

            if not user.check_password(senha_atual):
                flash('Senha atual incorreta.', 'error')
                return redirect(url_for('configuracoes'))
            if len(nova_senha) < 6:
                flash('A nova senha deve ter no mínimo 6 caracteres.', 'error')
                return redirect(url_for('configuracoes'))
            if nova_senha != confirmar:
                flash('As senhas não coincidem.', 'error')
                return redirect(url_for('configuracoes'))

            user.set_password(nova_senha)
            db.session.commit()
            flash('Senha alterada com sucesso!', 'success')

        return redirect(url_for('configuracoes'))

    return render_template('configuracoes.html', user=user)

# ──────────────── API (JSON) ────────────────

@app.route('/api/indicators')
@login_required
def api_indicators():
    today = date.today()
    return jsonify({
        'total': Task.query.filter(Task.status != 'cancelado').count(),
        'concluido': Task.query.filter_by(status='concluido').count(),
        'em_andamento': Task.query.filter_by(status='em_andamento').count(),
        'atrasado': Task.query.filter(Task.deadline < today, Task.status.notin_(['concluido','cancelado'])).count(),
        'backlog': Task.query.filter_by(status='backlog').count(),
        'revisao': Task.query.filter_by(status='revisao').count(),
    })

# ──────────────── RELATÓRIOS ────────────────

@app.route('/relatorios')
@login_required
def relatorios():
    today = date.today()
    user_f = request.args.get('user_id', '', type=str)

    base_query = Task.query
    if user_f:
        base_query = base_query.filter_by(responsible_id=int(user_f))
    all_tasks = base_query.order_by(Task.created_at.desc()).all()

    # Indicadores gerais
    total       = len(all_tasks)
    concluidas  = [t for t in all_tasks if t.status == 'concluido']
    canceladas  = [t for t in all_tasks if t.status == 'cancelado']
    em_aberto   = [t for t in all_tasks if t.status not in ('concluido', 'cancelado')]
    atrasadas   = [t for t in em_aberto if t.deadline and t.deadline < today]

    # Tempo médio de conclusão (dias)
    tempos = [t.work_time_days for t in concluidas if t.work_time_days is not None]
    avg_conclusao = round(sum(tempos) / len(tempos), 1) if tempos else None

    # Por responsavel
    users = User.query.filter_by(active=True).order_by(User.name).all()
    por_responsavel = []
    for u in users:
        utasks = [t for t in all_tasks if t.responsible_id == u.id]
        if utasks:
            ut_conc = [t for t in utasks if t.status == 'concluido']
            ut_open = [t for t in utasks if t.status not in ('concluido', 'cancelado')]
            tt = [t.work_time_days for t in ut_conc if t.work_time_days is not None]
            por_responsavel.append({
                'user': u,
                'total': len(utasks),
                'concluidas': len(ut_conc),
                'em_aberto': len(ut_open),
                'avg_dias': round(sum(tt)/len(tt), 1) if tt else None,
            })

    # Por categoria
    cat_query = db.session.query(Task.category, db.func.count(Task.id))
    if user_f:
        cat_query = cat_query.filter(Task.responsible_id == int(user_f))
    cats = cat_query.group_by(Task.category).all()
    por_categoria = sorted(cats, key=lambda x: x[1], reverse=True)

    # Em andamento e Revisão com tempo decorrido
    em_progresso = [t for t in all_tasks if t.status in ('em_andamento', 'revisao')]

    # Usuário filtrado
    user_filtrado = User.query.get(int(user_f)) if user_f else None

    return render_template('relatorios.html',
        today=today,
        total=total,
        concluidas=concluidas,
        canceladas=canceladas,
        em_aberto=em_aberto,
        atrasadas=atrasadas,
        avg_conclusao=avg_conclusao,
        por_responsavel=por_responsavel,
        por_categoria=por_categoria,
        em_progresso=em_progresso,
        all_tasks=all_tasks,
        users=users,
        user_f=user_f,
        user_filtrado=user_filtrado,
    )

# ──────────────── INIT DB ────────────────

def create_initial_data():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(
                name='Administrador',
                email='admin@osdev.local',
                username='admin',
                role='admin',
                avatar_color='#E05C5C',
            )
            admin.set_password('admin123')
            db.session.add(admin)

            dev1 = User(name='Otávio August', email='otavio@osdev.local', username='otavio', role='dev', avatar_color='#4A90D9')
            dev1.set_password('dev123')
            dev2 = User(name='Ana Lima', email='ana@osdev.local', username='ana', role='dev', avatar_color='#27AE60')
            dev2.set_password('dev123')
            db.session.add_all([dev1, dev2])
            db.session.flush()

            tasks_seed = [
                Task(os_number='OS-202406-0001', title='Configurar ambiente Docker', description='Setup completo do ambiente de desenvolvimento com Docker Compose.', status='concluido', priority='alta', category='infraestrutura', responsible_id=dev1.id, created_by_id=admin.id, deadline=date.today() - timedelta(days=5), completed_at=datetime.utcnow()),
                Task(os_number='OS-202406-0002', title='Implementar módulo de autenticação JWT', description='Desenvolver sistema de login com tokens JWT e refresh token.', status='em_andamento', priority='urgente', category='backend', responsible_id=dev1.id, created_by_id=admin.id, deadline=date.today() + timedelta(days=2)),
                Task(os_number='OS-202406-0003', title='Design do dashboard de indicadores', description='Criar layout e componentes do painel de indicadores.', status='revisao', priority='alta', category='frontend', responsible_id=dev2.id, created_by_id=admin.id, deadline=date.today() + timedelta(days=1)),
                Task(os_number='OS-202406-0004', title='Integração API externa de CEP', description='Consumir API ViaCEP para preenchimento automático de endereços.', status='backlog', priority='media', category='backend', responsible_id=dev2.id, created_by_id=admin.id, deadline=date.today() + timedelta(days=10)),
                Task(os_number='OS-202406-0005', title='Testes unitários módulo de relatórios', description='Cobertura mínima de 80% nos testes do módulo de briefings.', status='backlog', priority='media', category='qualidade', responsible_id=None, created_by_id=admin.id, deadline=date.today() + timedelta(days=15)),
                Task(os_number='OS-202406-0006', title='Otimização de queries SQL', description='Refatorar queries lentas identificadas no profiling.', status='em_andamento', priority='alta', category='backend', responsible_id=dev1.id, created_by_id=admin.id, deadline=date.today() - timedelta(days=1)),
            ]
            db.session.add_all(tasks_seed)
            db.session.commit()
            print("✅ Dados iniciais criados. Login: admin / admin123")


if __name__ == '__main__':
    create_initial_data()
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True,
        threaded=True,
        use_reloader=False,
    )

