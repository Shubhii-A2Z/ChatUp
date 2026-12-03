from configs import get_settings
from langgraph.store.postgres import PostgresStore


def build_store()->PostgresStore:
    settings=get_settings()
    store=PostgresStore.from_conn_string(settings.database_url)
    store.setup()
    return store