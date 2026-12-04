from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Session

from app.config.settings import DATABASE

class Base(DeclarativeBase):
    pass

def make_engine(path=DATABASE):
    engine = create_engine(URL.create("sqlite", database=str(path)),
                           connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def configure(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine

def initialize(engine):
    from app.config.products import CATALOG, TERMS, PREMIUM, MAX_LIMIT
    from app.models import event, policy, product, user
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        tables = {r[0] for r in conn.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='table'")}
        columns = {r[1] for r in conn.exec_driver_sql("PRAGMA table_info(policies)")}
        if "user_id" not in columns:
            conn.exec_driver_sql("ALTER TABLE policies ADD COLUMN user_id TEXT REFERENCES users(id)")
        if "claims" in tables:
            conn.exec_driver_sql("""INSERT OR IGNORE INTO events (id, policy_id, event, happened, damage, result)
                                    SELECT id, policy_id, event, happened, damage, result FROM claims""")
        with Session(bind=conn) as session:
            if session.get(product.InsuranceProduct, "tech") is None:
                session.add(product.InsuranceProduct(id="tech", name="Микрополис для техники",
                                                     terms=TERMS, premium=PREMIUM, limit=MAX_LIMIT))
                session.flush()
            for sku, (name, price) in CATALOG.items():
                if session.get(product.Product, sku) is None:
                    session.add(product.Product(id=sku, name=name, price=price,
                                                category="Техника", insurance_id="tech"))
            session.flush()
