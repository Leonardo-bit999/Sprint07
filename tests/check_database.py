import sqlite3

connection = sqlite3.connect("data/historico.db")

integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]

tables = connection.execute(
    "SELECT name FROM sqlite_master WHERE type = ?", ("table",)
).fetchall()

records = connection.execute("SELECT COUNT(*) FROM interacoes").fetchone()[0]

print("Integridade:", integrity)
print("Tabelas:", tables)
print("Registros:", records)

connection.close()
