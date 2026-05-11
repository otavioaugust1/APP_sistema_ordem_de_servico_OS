"""
INICIA.PY — Inicialização do banco de dados e usuários padrão
Execute este script uma vez antes de rodar o app pela primeira vez.

Uso:
    python INICIA.PY

Estrutura SQL de referência: sql/estrutura.sql
"""

import os
import sqlite3
from pathlib import Path

from app import app, db, User

# Caminhos base
BASE_DIR = Path(__file__).parent
SQL_FILE = BASE_DIR / "sql" / "estrutura.sql"
DB_FILE  = BASE_DIR / "instance" / "os_dev.db"


def exibir_sql():
    """Lê e exibe o conteúdo do arquivo sql/estrutura.sql."""
    if SQL_FILE.exists():
        print(f"\n{'─'*60}")
        print(f"  Estrutura SQL de referência: {SQL_FILE.relative_to(BASE_DIR)}")
        print(f"{'─'*60}")
        print(SQL_FILE.read_text(encoding="utf-8"))
        print(f"{'─'*60}\n")
    else:
        print(f"⚠️  Arquivo SQL não encontrado: {SQL_FILE}")


def criar_banco():
    """Cria todas as tabelas via SQLAlchemy ORM (baseado nos models do app.py)."""
    with app.app_context():
        db.create_all()
        print(f"✅ Banco de dados criado/verificado: {DB_FILE}")
        _criar_usuarios_padrao()


def _criar_usuarios_padrao():
    """Cria os usuários padrão caso ainda não existam."""
    usuarios = [
        dict(
            name="Administrador",
            email="admin@osdev.local",
            username="admin",
            password="admin123",
            role="admin",
            avatar_color="#E05C5C",
        )]

    criados = []
    for dados in usuarios:
        if not User.query.filter_by(username=dados["username"]).first():
            u = User(
                name=dados["name"],
                email=dados["email"],
                username=dados["username"],
                role=dados["role"],
                avatar_color=dados["avatar_color"],
            )
            u.set_password(dados["password"])
            db.session.add(u)
            criados.append(dados["username"])

    if criados:
        db.session.commit()
        print(f"✅ Usuários criados: {', '.join(criados)}")
        print()
        print("  Credenciais padrão:")
        print("  ┌──────────────────────────────────┐")
        print("  │  Usuário  │  Senha    │  Perfil   │")
        print("  ├──────────────────────────────────┤")
        print("  │  admin    │  admin123 │  admin    │")
        print("  └──────────────────────────────────┘")
        print()
        print("  ⚠️  Altere as senhas padrão após o primeiro acesso!")
    else:
        print("ℹ️  Usuários padrão já existem — nenhuma alteração feita.")


if __name__ == "__main__":
    # Exibe a estrutura SQL de referência
    exibir_sql()

    # Cria o banco e os usuários padrão
    criar_banco()

    print()
    print("Tudo pronto! Execute 'python app.py' para iniciar o sistema.")
