import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from app.models.project import Project
from app.models.user import User


def test_unique_email_constraint_and_rollback(db_session):
    first = User(email="dup@example.com", full_name="First", hashed_password="hashed-password")
    db_session.add(first)
    db_session.commit()

    duplicate = User(email="dup@example.com", full_name="Second", hashed_password="hashed-password")
    db_session.add(duplicate)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    assert db_session.query(User).filter_by(email="dup@example.com").count() == 1


def test_foreign_key_constraint_and_cascade_delete(db_session):
    orphan = Project(name="Orphan", owner_id=999999)
    db_session.add(orphan)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    owner = User(email="owner@example.com", full_name="Owner", hashed_password="hashed-password")
    db_session.add(owner)
    db_session.commit()
    db_session.refresh(owner)

    project = Project(name="Owned", owner_id=owner.id)
    db_session.add(project)
    db_session.commit()

    db_session.delete(owner)
    db_session.commit()

    assert db_session.query(Project).count() == 0


def test_alembic_upgrade_and_downgrade(tmp_path, monkeypatch):
    db_file = tmp_path / "migration_test.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    monkeypatch.setattr("app.core.config.settings.database_url", db_url)

    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")

    from sqlalchemy import create_engine

    engine = create_engine(db_url)
    tables = set(inspect(engine).get_table_names())
    assert {"users", "projects", "alembic_version"}.issubset(tables)

    command.downgrade(alembic_cfg, "base")
    tables_after = set(inspect(engine).get_table_names())
    assert "users" not in tables_after
    assert "projects" not in tables_after
    engine.dispose()
