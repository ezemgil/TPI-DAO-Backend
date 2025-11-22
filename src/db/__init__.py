from .init_db import initialize_database
try:
	initialize_database()
except Exception as exc:
	raise
