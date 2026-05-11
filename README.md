# OS/Dev — Sistema de Ordens de Serviço para Desenvolvimento

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow?style=flat-square)

> Plataforma web Flask para gerenciamento de tarefas de desenvolvimento com Kanban, alertas de prazo e dashboard de indicadores.

---

## 🚀 Início Rápido

### 1. Clonar e instalar dependências

```bash
git clone https://github.com/seu-usuario/APP_sistema_ordem_de_servico_OS.git
cd APP_sistema_ordem_de_servico_OS

python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 2. Inicializar o banco de dados

> Execute **uma única vez** antes de rodar o app pela primeira vez.

```bash
python inicio.py
```

Isso cria as tabelas no banco SQLite e o usuário administrador padrão.

### 3. Iniciar o servidor

```bash
python app.py
```

### 4. Acessar

```
http://localhost:5001
```

---

## 🔑 Acessos Padrão

| Usuário | Senha      | Perfil        |
|---------|------------|---------------|
| `admin` | `admin123` | Administrador |

> ⚠️ **Altere a senha padrão após o primeiro acesso!**

---

## ✨ Funcionalidades

### 📊 Dashboard
- KPIs em tempo real: total, concluídas, em andamento, atrasadas
- Gráfico de distribuição por status
- Carga de trabalho por desenvolvedor
- **Alertas automáticos** de OS atrasadas e próximas do vencimento
- Auto-refresh via API REST a cada 30 segundos

### 🗂 Kanban (estilo Trello)
- 4 colunas: Backlog → Em Andamento → Revisão → Concluído
- **Drag-and-drop** entre colunas (via API)
- Cores por prioridade (Baixa / Média / Alta / Urgente)
- Indicadores de prazo nos cards
- Contadores por coluna em tempo real

### 📋 Ordens de Serviço
- Numeração automática: `OS-YYYYMM-XXXX`
- Filtros: status, prioridade, responsável, busca
- Campos: título, descrição, status, prioridade, categoria, responsável, prazo
- **Sistema de comentários** por OS
- Move rápido de status sem sair da tela de detalhe
- Indicadores visuais de atraso

### 👥 Gestão de Usuários (admin)
- Criar usuários com cor de avatar personalizada
- Perfis: `admin` / `dev` / `viewer`
- Ativar/desativar usuários
- Reset de senha pelo administrador
- Visualização de carga por usuário

### 🔔 Alertas de Prazo
- Badge vermelho no menu para OS atrasadas
- Badge amarelo para OS vencendo em até 2 dias
- Chips de alerta na topbar
- Destaque visual em tabelas e kanban

### 📈 Relatórios
- Indicadores gerais de desempenho
- OS em andamento com tempo decorrido
- Histórico de OS concluídas e canceladas
- Desempenho por responsável com taxa de conclusão
- Distribuição por categoria
- Exportação via impressão / PDF

---

## 🗃 Estrutura do Projeto

```
APP_sistema_ordem_de_servico_OS/
├── app.py              # Flask app principal (rotas, models, lógica)
├── inicio.py           # Inicialização do banco e usuários padrão
├── requirements.txt    # Dependências Python
├── sql/
│   └── estrutura.sql   # Estrutura SQL de referência
├── instance/
│   └── os_dev.db       # SQLite (gerado pelo inicio.py)
├── templates/
│   ├── base.html       # Layout base com sidebar
│   ├── login.html      # Página de login
│   ├── dashboard.html  # Dashboard com indicadores
│   ├── kanban.html     # Board estilo Trello
│   ├── tasks.html      # Lista de OS com filtros
│   ├── task_form.html  # Criar/editar OS
│   ├── task_detail.html# Detalhe + comentários
│   ├── relatorios.html # Relatórios e métricas
│   ├── usuarios.html   # Gestão de usuários
│   ├── usuario_form.html
│   └── configuracoes.html
└── static/
    ├── css/style.css   # Design system dark
    └── js/main.js      # Animações e interações
```

---

## 🛠 Stack

![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=flat-square&logo=flask)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-red?style=flat-square)
![HTML5](https://img.shields.io/badge/HTML5-Frontend-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-Estilo-1572B6?style=flat-square&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?style=flat-square&logo=javascript&logoColor=black)

| Camada | Tecnologia |
|--------|-----------|
| Backend | Python 3.x + Flask 3 |
| ORM | Flask-SQLAlchemy + SQLite |
| Auth | Flask-Login + Werkzeug (bcrypt) |
| Frontend | HTML5 + CSS3 puro + Vanilla JS |
| Fontes | JetBrains Mono + Sora (Google Fonts) |

---

## 📡 API Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/api/indicators` | JSON com KPIs do dashboard |
| `POST` | `/task/<id>/status` | Atualiza status (Kanban drag-and-drop) |

---

## 🔐 Perfis de Acesso

| Ação | Admin | Dev | Viewer |
|------|:-----:|:---:|:------:|
| Ver dashboard | ✅ | ✅ | ✅ |
| Ver relatórios | ✅ | ✅ | ✅ |
| Criar OS | ✅ | ✅ | ❌ |
| Editar OS | ✅ | ✅ | ❌ |
| Remover/Cancelar OS | ✅ | ❌ | ❌ |
| Gerenciar usuários | ✅ | ❌ | ❌ |
| Resetar senhas | ✅ | ❌ | ❌ |

---

## 📄 Licença

Este projeto está licenciado sob a [MIT License](LICENSE).

---

## 👨‍💻 Autor

**Otavio Augusto**
📧 [otavioaugust@gmail.com](mailto:otavioaugust@gmail.com)

---

## 🤝 Contribuições

Contribuições são bem-vindas! Por favor:

1. Fork o repositório
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 📞 Suporte

Para dúvidas, issues ou sugestões, abra uma [GitHub Issue](../../issues).
