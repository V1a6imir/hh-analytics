from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / 'schema.sql'


def get_connection(path=":memory:"):
	conn = sqlite3.connect(path)

	return conn

def init_db(conn):

	with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
		schema_sql = f.read()

	with conn:
		conn.executescript(schema_sql)

