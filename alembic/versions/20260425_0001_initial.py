"""initial schema"""

from alembic import op
import sqlalchemy as sa


revision = "20260425_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("plan", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("idx_users_email_active", "users", ["email", "is_active"], unique=False)
    op.create_table(
        "urls",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=True),
        sa.Column("short_code", sa.String(length=32), nullable=False),
        sa.Column("original_url", sa.Text(), nullable=False),
        sa.Column("normalized_url", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("custom_alias", sa.Boolean(), nullable=False),
        sa.Column("redirect_type", sa.SmallInteger(), nullable=False),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_flagged", sa.Boolean(), nullable=False),
        sa.Column("click_count", sa.BigInteger(), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("short_code"),
    )
    op.create_index("idx_urls_short_code", "urls", ["short_code"], unique=False)
    op.create_index("idx_urls_user_created", "urls", ["user_id", "created_at"], unique=False)
    op.create_index("idx_urls_user_active", "urls", ["user_id", "is_active"], unique=False)
    op.create_index("idx_urls_expiration", "urls", ["expires_at"], unique=False)
    op.create_index(
        "idx_urls_lookup_covering",
        "urls",
        ["short_code", "is_active", "is_flagged", "expires_at"],
        unique=False,
    )
    op.create_table(
        "url_analytics_events",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("url_id", sa.BigInteger(), nullable=False),
        sa.Column("short_code", sa.String(length=32), nullable=False),
        sa.Column("ip_hash", sa.String(length=128), nullable=True),
        sa.Column("country_code", sa.String(length=8), nullable=True),
        sa.Column("region", sa.String(length=128), nullable=True),
        sa.Column("city", sa.String(length=128), nullable=True),
        sa.Column("referer", sa.Text(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("device_type", sa.String(length=32), nullable=True),
        sa.Column("os_name", sa.String(length=64), nullable=True),
        sa.Column("browser_name", sa.String(length=64), nullable=True),
        sa.Column("bot_detected", sa.Boolean(), nullable=False),
        sa.Column("event_time", sa.TIMESTAMP(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["url_id"], ["urls.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_analytics_url_id_event_time", "url_analytics_events", ["url_id", "event_time"], unique=False)
    op.create_index(
        "idx_analytics_short_code_event_time",
        "url_analytics_events",
        ["short_code", "event_time"],
        unique=False,
    )
    op.create_index(
        "idx_analytics_country_event_time",
        "url_analytics_events",
        ["country_code", "event_time"],
        unique=False,
    )
    op.create_index(
        "idx_analytics_device_event_time",
        "url_analytics_events",
        ["device_type", "event_time"],
        unique=False,
    )
    op.create_index("ix_url_analytics_events_event_time", "url_analytics_events", ["event_time"], unique=False)
    op.create_index("ix_url_analytics_events_short_code", "url_analytics_events", ["short_code"], unique=False)
    op.create_index("ix_url_analytics_events_url_id", "url_analytics_events", ["url_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_url_analytics_events_url_id", table_name="url_analytics_events")
    op.drop_index("ix_url_analytics_events_short_code", table_name="url_analytics_events")
    op.drop_index("ix_url_analytics_events_event_time", table_name="url_analytics_events")
    op.drop_index("idx_analytics_device_event_time", table_name="url_analytics_events")
    op.drop_index("idx_analytics_country_event_time", table_name="url_analytics_events")
    op.drop_index("idx_analytics_short_code_event_time", table_name="url_analytics_events")
    op.drop_index("idx_analytics_url_id_event_time", table_name="url_analytics_events")
    op.drop_table("url_analytics_events")
    op.drop_index("idx_urls_lookup_covering", table_name="urls")
    op.drop_index("idx_urls_expiration", table_name="urls")
    op.drop_index("idx_urls_user_active", table_name="urls")
    op.drop_index("idx_urls_user_created", table_name="urls")
    op.drop_index("idx_urls_short_code", table_name="urls")
    op.drop_table("urls")
    op.drop_index("idx_users_email_active", table_name="users")
    op.drop_table("users")
