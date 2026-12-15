PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('admin', 'consulta')),
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL COLLATE NOCASE UNIQUE,
    descricao TEXT
);

CREATE TABLE IF NOT EXISTS locais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL COLLATE NOCASE,
    unidade TEXT NOT NULL COLLATE NOCASE,
    tipo TEXT NOT NULL,
    descricao TEXT,
    responsavel TEXT,
    UNIQUE (nome, unidade)
);

CREATE TABLE IF NOT EXISTS equipamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT NOT NULL UNIQUE
        CHECK (codigo GLOB 'PAT-[0-9][0-9][0-9][0-9][0-9]'),
    nome TEXT NOT NULL,
    marca TEXT,
    modelo TEXT,
    numero_serie TEXT UNIQUE,
    categoria_id INTEGER NOT NULL,
    local_id INTEGER NOT NULL,
    data_aquisicao TEXT NOT NULL,
    valor REAL NOT NULL CHECK (valor >= 0),
    estado TEXT NOT NULL CHECK (
        estado IN ('Em uso', 'Em estoque', 'Em manutenção', 'Baixado')
    ),
    observacoes TEXT,
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE RESTRICT,
    FOREIGN KEY (local_id) REFERENCES locais(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS transferencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipamento_id INTEGER NOT NULL,
    local_origem_id INTEGER NOT NULL,
    local_destino_id INTEGER NOT NULL,
    usuario_id INTEGER NOT NULL,
    data_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    observacao TEXT,
    CHECK (local_origem_id <> local_destino_id),
    FOREIGN KEY (equipamento_id) REFERENCES equipamentos(id) ON DELETE CASCADE,
    FOREIGN KEY (local_origem_id) REFERENCES locais(id) ON DELETE RESTRICT,
    FOREIGN KEY (local_destino_id) REFERENCES locais(id) ON DELETE RESTRICT,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT
);
