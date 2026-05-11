-- ============================================================
--  OS/Dev · Estrutura do Banco de Dados (SQLite)
--  Gerado para referência e inicialização manual.
--  O sistema usa SQLAlchemy — rode INICIA.PY para criar
--  as tabelas automaticamente via ORM.
-- ============================================================

-- ------------------------------------------------------------
--  TABELA: users
--  Usuários do sistema (admins, devs, viewers)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER      PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(200) NOT NULL,
    role          VARCHAR(20)  NOT NULL DEFAULT 'dev',        -- admin | dev | viewer
    avatar_color  VARCHAR(7)   NOT NULL DEFAULT '#4A90D9',
    active        BOOLEAN      NOT NULL DEFAULT 1,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
--  TABELA: tasks
--  Ordens de Serviço
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tasks (
    id              INTEGER      PRIMARY KEY AUTOINCREMENT,
    os_number       VARCHAR(20)  NOT NULL UNIQUE,             -- ex: OS-202406-0001
    title           VARCHAR(200) NOT NULL,
    description     TEXT         NOT NULL DEFAULT '',
    status          VARCHAR(30)  NOT NULL DEFAULT 'backlog',  -- backlog | em_andamento | revisao | concluido | cancelado
    priority        VARCHAR(20)  NOT NULL DEFAULT 'media',    -- baixa | media | alta | urgente
    category        VARCHAR(50)  NOT NULL DEFAULT 'desenvolvimento',
    responsible_id  INTEGER      REFERENCES users(id) ON DELETE SET NULL,
    created_by_id   INTEGER      NOT NULL REFERENCES users(id),
    deadline        DATE,
    completed_at    DATETIME,
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
--  TABELA: comments
--  Comentários vinculados às OS
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS comments (
    id         INTEGER  PRIMARY KEY AUTOINCREMENT,
    task_id    INTEGER  NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    user_id    INTEGER  NOT NULL REFERENCES users(id),
    content    TEXT     NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
--  ÍNDICES para performance
-- ------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_tasks_status       ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_priority     ON tasks(priority);
CREATE INDEX IF NOT EXISTS idx_tasks_responsible  ON tasks(responsible_id);
CREATE INDEX IF NOT EXISTS idx_tasks_deadline     ON tasks(deadline);
CREATE INDEX IF NOT EXISTS idx_comments_task      ON comments(task_id);
