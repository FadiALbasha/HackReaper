"""create hack reaper core tables

Revision ID: 3ecca430fd3b
Revises:
Create Date: 2026-03-29 22:19:20.646026

"""
from alembic import op
import sqlalchemy as sa


revision = "3ecca430fd3b"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "attack_types",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("severity_default", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_attack_types_code"), "attack_types", ["code"], unique=True)

    op.create_table(
        "honeypots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("honeypot_key", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=True),
        sa.Column("service_type", sa.String(length=80), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=True),
        sa.Column("location", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("honeypot_key"),
    )
    op.create_index(op.f("ix_honeypots_honeypot_key"), "honeypots", ["honeypot_key"], unique=True)

    op.create_table(
        "attack_events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("event_uuid", sa.String(length=36), nullable=False),
        sa.Column("honeypot_id", sa.Integer(), nullable=True),
        sa.Column("honeypot_key", sa.String(length=80), nullable=False),
        sa.Column("attack_type_id", sa.Integer(), nullable=True),
        sa.Column("attack_type", sa.String(length=64), nullable=False),
        sa.Column("source_ip", sa.String(length=45), nullable=False),
        sa.Column("source_port", sa.Integer(), nullable=True),
        sa.Column("destination_port", sa.Integer(), nullable=True),
        sa.Column("protocol", sa.String(length=16), nullable=True),
        sa.Column("method", sa.String(length=12), nullable=True),
        sa.Column("path", sa.String(length=512), nullable=True),
        sa.Column("query_string", sa.Text(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("payload", sa.Text(), nullable=True),
        sa.Column("country", sa.String(length=80), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("severity", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("received_at", sa.DateTime(), nullable=False),
        sa.Column("raw", sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(["attack_type_id"], ["attack_types.id"]),
        sa.ForeignKeyConstraint(["honeypot_id"], ["honeypots.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("event_uuid"),
    )
    op.create_index(op.f("ix_attack_events_event_uuid"), "attack_events", ["event_uuid"], unique=True)
    op.create_index(op.f("ix_attack_events_honeypot_id"), "attack_events", ["honeypot_id"], unique=False)
    op.create_index(op.f("ix_attack_events_honeypot_key"), "attack_events", ["honeypot_key"], unique=False)
    op.create_index(op.f("ix_attack_events_attack_type_id"), "attack_events", ["attack_type_id"], unique=False)
    op.create_index(op.f("ix_attack_events_attack_type"), "attack_events", ["attack_type"], unique=False)
    op.create_index(op.f("ix_attack_events_source_ip"), "attack_events", ["source_ip"], unique=False)
    op.create_index(op.f("ix_attack_events_country"), "attack_events", ["country"], unique=False)
    op.create_index(op.f("ix_attack_events_severity"), "attack_events", ["severity"], unique=False)
    op.create_index(op.f("ix_attack_events_created_at"), "attack_events", ["created_at"], unique=False)
    op.create_index(op.f("ix_attack_events_received_at"), "attack_events", ["received_at"], unique=False)
    op.create_index("ix_attack_events_created_type", "attack_events", ["created_at", "attack_type"], unique=False)
    op.create_index("ix_attack_events_created_honeypot", "attack_events", ["created_at", "honeypot_key"], unique=False)
    op.create_index("ix_attack_events_created_source", "attack_events", ["created_at", "source_ip"], unique=False)


def downgrade():
    op.drop_index("ix_attack_events_created_source", table_name="attack_events")
    op.drop_index("ix_attack_events_created_honeypot", table_name="attack_events")
    op.drop_index("ix_attack_events_created_type", table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_received_at"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_created_at"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_severity"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_country"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_source_ip"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_attack_type"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_attack_type_id"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_honeypot_key"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_honeypot_id"), table_name="attack_events")
    op.drop_index(op.f("ix_attack_events_event_uuid"), table_name="attack_events")
    op.drop_table("attack_events")
    op.drop_index(op.f("ix_honeypots_honeypot_key"), table_name="honeypots")
    op.drop_table("honeypots")
    op.drop_index(op.f("ix_attack_types_code"), table_name="attack_types")
    op.drop_table("attack_types")
