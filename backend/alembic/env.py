# Alembic ko hamare models aur database se connect karna hai.
from logging.config import fileConfig

from alembic import context

# Saare models import karne se tamam tables metadata me aa jati hain.
import app.models  # noqa: F401
from app.core.database import Base, engine

# Alembic ki config file se settings parhta hai.
config = context.config

# Logging settings load karo, agar config file mojood hai.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Alembic in tables ko dekh kar migration banayega.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Database se connect kiye baghair migration SQL banana."""
    context.configure(
        url=engine.url.render_as_string(hide_password=False),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Asli database se connect karke migration chalana."""
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# Alembic khud decide karega offline chalana hai ya online.
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()