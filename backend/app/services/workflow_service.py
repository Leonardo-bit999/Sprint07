import sqlite3
import logging

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

logger = logging.getLogger(__name__)


class WorkflowService:

    # Regras para transformar impacto em prioridade
    IMPACT_TO_PRIORITY = {
        "baixo": "baixa",
        "medio": "media",
        "alto": "alta",
        "critico": "critica",
    }

    def __init__(self):

        project_root = Path(__file__).resolve().parents[3]

        self.database_path = project_root / "data" / "historico.db"

        self.database_path.parent.mkdir(parents=True, exist_ok=True)

        self.initialize_database()

    @contextmanager
    def get_connection(self):

        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row

        # Habilita o controle de chaves estrangeiras
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def initialize_database(self):

        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS chamados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    protocolo TEXT NOT NULL UNIQUE,
                    session_id TEXT,
                    solicitante TEXT NOT NULL,
                    sistema TEXT NOT NULL,
                    descricao TEXT NOT NULL,
                    impacto TEXT NOT NULL,
                    prioridade TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'aberto',
                    criado_em TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS notificacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chamado_id INTEGER NOT NULL,
                    destinatario TEXT NOT NULL,
                    canal TEXT NOT NULL,
                    mensagem TEXT NOT NULL,
                    status TEXT NOT NULL,
                    criado_em TEXT NOT NULL,

                    FOREIGN KEY (chamado_id)
                    REFERENCES chamados(id)
                    ON DELETE CASCADE
                )
            """)

    def create_ticket(self, session_id, solicitante, sistema, descricao, impacto):

        impacto = impacto.strip().lower()

        if impacto not in self.IMPACT_TO_PRIORITY:
            raise ValueError("Nível de impacto inválido.")

        prioridade = self.IMPACT_TO_PRIORITY[impacto]

        created_at = datetime.now(timezone.utc).isoformat()

        protocol = f"CH-{uuid4().hex[:8].upper()}"

        notification_message = (
            f"Novo chamado {protocol}. "
            f"Sistema: {sistema}. "
            f"Impacto: {impacto}. "
            f"Prioridade: {prioridade}."
        )

        with self.get_connection() as connection:

            cursor = connection.execute(
                """
                INSERT INTO chamados (
                    protocolo,
                    session_id,
                    solicitante,
                    sistema,
                    descricao,
                    impacto,
                    prioridade,
                    status,
                    criado_em
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    protocol,
                    session_id,
                    solicitante,
                    sistema,
                    descricao,
                    impacto,
                    prioridade,
                    "aberto",
                    created_at,
                ),
            )

            ticket_id = cursor.lastrowid

            # Registra automaticamente a notificação
            notification_cursor = connection.execute(
                """
                INSERT INTO notificacoes (
                    chamado_id,
                    destinatario,
                    canal,
                    mensagem,
                    status,
                    criado_em
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    ticket_id,
                    "equipe-suporte",
                    "simulado",
                    notification_message,
                    "registrada",
                    created_at,
                ),
            )

            notification_id = notification_cursor.lastrowid

        logger.info(
            "Chamado %s criado e notificação %s registrada.", protocol, notification_id
        )

        return {
            "id": ticket_id,
            "protocolo": protocol,
            "session_id": session_id,
            "solicitante": solicitante,
            "sistema": sistema,
            "descricao": descricao,
            "impacto": impacto,
            "prioridade": prioridade,
            "status": "aberto",
            "criado_em": created_at,
            "notificacao": {
                "id": notification_id,
                "destinatario": "equipe-suporte",
                "canal": "simulado",
                "status": "registrada",
                "mensagem": notification_message,
            },
        }

    def list_tickets(self, limit=50, status=None):

        if not 1 <= limit <= 100:
            raise ValueError("O limite deve estar entre 1 e 100.")

        with self.get_connection() as connection:

            if status:
                rows = connection.execute(
                    """
                    SELECT *
                    FROM chamados
                    WHERE status = ?
                    ORDER BY id DESC
                    LIMIT ?
                """,
                    (status, limit),
                ).fetchall()

            else:
                rows = connection.execute(
                    """
                    SELECT *
                    FROM chamados
                    ORDER BY id DESC
                    LIMIT ?
                """,
                    (limit,),
                ).fetchall()

        return [dict(row) for row in rows]

    def list_notifications(self, limit=50):

        if not 1 <= limit <= 100:
            raise ValueError("O limite deve estar entre 1 e 100.")

        with self.get_connection() as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM notificacoes
                ORDER BY id DESC
                LIMIT ?
            """,
                (limit,),
            ).fetchall()

        return [dict(row) for row in rows]
