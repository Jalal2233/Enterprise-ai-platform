# File aur folder ke path handle karne ke liye Path use kar rahe hain.
from pathlib import Path

# Database connection aur session banane ke liye SQLAlchemy use kar rahe hain.
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Backend settings se DATABASE_URL lene ke liye ye function chahiye.
from app.core.config import BACKEND_DIR, get_settings


# .env file se database ki setting load kar rahe hain.
settings = get_settings()


# Database ka final address yahan rakhenge.
database_url = settings.database_url


# Agar SQLite database ka relative path hai to usay backend folder se jor do.
# Is se terminal kisi bhi folder me ho, database hamesha sahi jagah banega.
if database_url.startswith("sqlite:///./"):
    relative_path = database_url.removeprefix("sqlite:///./")
    database_path = BACKEND_DIR / relative_path

    # Database file se pehle us ka folder bana rahe hain.
    database_path.parent.mkdir(parents=True, exist_ok=True)

    # Windows path ko SQLite ke samajhne wale format me badal rahe hain.
    database_url = f"sqlite:///{database_path.as_posix()}"


# SQLite ke liye ek extra setting chahiye hoti hai.
# PostgreSQL par ye setting use nahi hogi.
connect_args = (
    {"check_same_thread": False}
    if database_url.startswith("sqlite")
    else {}
)


# Engine database se asal connection banata hai.
engine = create_engine(
    database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)


# SQLite me foreign key rules ko ON kar rahe hain.
# Is se galat user ya workspace ke sath data connect nahi hoga.
if database_url.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# SessionLocal har request ke liye naya database session banayega.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


# Tamam database table classes is Base class se banengi.
class Base(DeclarativeBase):
    pass


# Ye function API ko database session dega.
# Request khatam hone par session lazmi band ho jayega.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()