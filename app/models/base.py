from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here for Alembic to discover them
def import_models():
    pass
