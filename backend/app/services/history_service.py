import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

class HistoryService:

    def __init__(self):
        project_root = Path(__file__).resolve().parents[3]

        self.database_path = (
            project_root / "data" / "historico.db"
        )

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize_database()

    @contextmanager
    def get_connection(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row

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
                CREATE TABLE IF NOT EXISTS interacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    pergunta TEXT NOT NULL,
                    resposta TEXT NOT NULL,
                    fontes TEXT,
                    status TEXT NOT NULL,
                    criado_em TEXT NOT NULL
                )
            """)

    def save_interaction(
        self,
        session_id,
        question,
        answer,
        sources,
        status="success"
    ):
        created_at = datetime.now(timezone.utc).isoformat()

        sources_json = json.dumps(
            sources,
            ensure_ascii=False
        )

        with self.get_connection() as connection:
            cursor = connection.execute("""
                INSERT INTO interacoes (
                    session_id,
                    pergunta,
                    resposta,
                    fontes,
                    status,
                    criado_em
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                question,
                answer,
                sources_json,
                status,
                created_at
            ))

            return cursor.lastrowid

    def get_history(self, limit=50, session_id=None):

        with self.get_connection() as connection:

            if session_id:
                rows = connection.execute("""
                    SELECT *
                    FROM interacoes
                    WHERE session_id = ?
                    ORDER BY id DESC
                    LIMIT ?
             """, (session_id, limit)).fetchall()

            else:
                rows = connection.execute("""
                    SELECT *
                    FROM interacoes
                    ORDER BY id DESC
                    LIMIT ?
             """, (limit,)).fetchall()

        history = []

        for row in rows:
            item = dict(row)

            item["fontes"] = json.loads(
                item["fontes"] or "[]"
        )

        history.append(item)

        return history
