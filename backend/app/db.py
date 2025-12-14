from sqlmodel import SQLModel, create_engine, Session

# Using a SQLite database file
DATABASE_URL = "sqlite:///./sweetshop.db"

engine = create_engine(
    DATABASE_URL,
    echo=True,                     # shows SQL in console (helps debugging)
    connect_args={"check_same_thread": False}  # required for SQLite
)

# Runs only once: creates tables if they don't exist
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

# Every request/session uses this
def get_session():
    with Session(engine) as session:
        yield session
