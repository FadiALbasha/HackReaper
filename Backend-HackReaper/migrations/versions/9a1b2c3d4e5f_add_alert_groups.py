"""add alert groups and aggregation fields

Revision ID: 9a1b2c3d4e5f
Revises: 3ecca430fd3b
Create Date: 2026-05-15
"""

from alembic import op
import sqlalchemy as sa


revision = "9a1b2c3d4e5f"
down_revision = "3ecca430fd3b"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "alert_groups",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("group_id", sa.String(length=120), nullable=False),
        sa.Column("source_ip", sa.String(length=45), nullable=False),
        sa.Column("geo_location", sa.String(length=120), nullable=True),
        sa.Column("classification", sa.String(length=40), nullable=True),
        sa.Column("total_events", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_risk_score", sa.Integer(), nullable=True),
        sa.Column("first_seen", sa.DateTime(), nullable=True),
        sa.Column("last_seen", sa.DateTime(), nullable=True),
        sa.Column("raw_group", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_alert_groups_group_id", "alert_groups", ["group_id"])
    op.create_index("ix_alert_groups_source_ip", "alert_groups", ["source_ip"])
    op.create_index("ix_alert_groups_classification", "alert_groups", ["classification"])
    op.create_index("ix_alert_groups_first_seen", "alert_groups", ["first_seen"])
    op.create_index("ix_alert_groups_last_seen", "alert_groups", ["last_seen"])
    op.create_index("ix_alert_groups_created_at", "alert_groups", ["created_at"])
    op.create_index("ix_alert_groups_source_classification", "alert_groups", ["source_ip", "classification"])
    op.create_index("ix_alert_groups_group_source", "alert_groups", ["group_id", "source_ip"])

    op.add_column("attack_events", sa.Column("alert_group_id", sa.Integer(), nullable=True))
    op.add_column("attack_events", sa.Column("sensor_type", sa.String(length=40), nullable=True))
    op.add_column("attack_events", sa.Column("event_style", sa.String(length=120), nullable=True))
    op.add_column("attack_events", sa.Column("risk_score", sa.Integer(), nullable=True))
    op.add_column("attack_events", sa.Column("raw_event", sa.JSON(), nullable=True))

    op.create_foreign_key(
        "fk_attack_events_alert_group_id_alert_groups",
        "attack_events",
        "alert_groups",
        ["alert_group_id"],
        ["id"],
    )

    op.create_index("ix_attack_events_alert_group_id", "attack_events", ["alert_group_id"])
    op.create_index("ix_attack_events_sensor_type_col", "attack_events", ["sensor_type"])
    op.create_index("ix_attack_events_event_style", "attack_events", ["event_style"])
    op.create_index("ix_attack_events_risk_score", "attack_events", ["risk_score"])
    op.create_index("ix_attack_events_group_created", "attack_events", ["alert_group_id", "created_at"])
    op.create_index("ix_attack_events_sensor_type", "attack_events", ["sensor_type", "attack_type"])


def downgrade():
    op.drop_index("ix_attack_events_sensor_type", table_name="attack_events")
    op.drop_index("ix_attack_events_group_created", table_name="attack_events")
    op.drop_index("ix_attack_events_risk_score", table_name="attack_events")
    op.drop_index("ix_attack_events_event_style", table_name="attack_events")
    op.drop_index("ix_attack_events_sensor_type_col", table_name="attack_events")
    op.drop_index("ix_attack_events_alert_group_id", table_name="attack_events")

    op.drop_constraint(
        "fk_attack_events_alert_group_id_alert_groups",
        "attack_events",
        type_="foreignkey",
    )

    op.drop_column("attack_events", "raw_event")
    op.drop_column("attack_events", "risk_score")
    op.drop_column("attack_events", "event_style")
    op.drop_column("attack_events", "sensor_type")
    op.drop_column("attack_events", "alert_group_id")

    op.drop_index("ix_alert_groups_group_source", table_name="alert_groups")
    op.drop_index("ix_alert_groups_source_classification", table_name="alert_groups")
    op.drop_index("ix_alert_groups_created_at", table_name="alert_groups")
    op.drop_index("ix_alert_groups_last_seen", table_name="alert_groups")
    op.drop_index("ix_alert_groups_first_seen", table_name="alert_groups")
    op.drop_index("ix_alert_groups_classification", table_name="alert_groups")
    op.drop_index("ix_alert_groups_source_ip", table_name="alert_groups")
    op.drop_index("ix_alert_groups_group_id", table_name="alert_groups")

    op.drop_table("alert_groups")
