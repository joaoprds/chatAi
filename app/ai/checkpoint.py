
from contextlib import contextmanager

from langgraph.checkpoint.postgres import PostgresSaver

from app.core.config import settings


@contextmanager
def get_checkpointer():

    with PostgresSaver.from_conn_string(
        settings.checkpoint_database_url
    ) as checkpointer:

        yield checkpointer


def setup_checkpointer() -> None:

    with get_checkpointer() as checkpointer:
        checkpointer.setup()


if __name__ == "__main__":
    setup_checkpointer()

    print("LangGraph checkpoint tables created.")
