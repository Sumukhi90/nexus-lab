"""Add authentication and resource ownership."""

from alembic import op
import sqlalchemy as sa

revision = "20270102_auth"
down_revision = "20270101_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "users" not in tables:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("email", sa.String(length=320), nullable=False),
            sa.Column("display_name", sa.String(length=100), nullable=False),
            sa.Column("password_hash", sa.String(length=255), nullable=False),
            sa.Column("role", sa.String(length=30), nullable=False),
            sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        )
    existing_indexes = {index["name"] for index in inspector.get_indexes("users")} if "users" in tables else set()
    if "ix_users_email" not in existing_indexes:
        op.create_index("ix_users_email", "users", ["email"], unique=True)

    tables = set(sa.inspect(bind).get_table_names())
    if "user_sessions" not in tables:
        op.create_table(
            "user_sessions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("token_hash", sa.String(length=64), nullable=False),
            sa.Column("expires_at", sa.DateTime(), nullable=False),
            sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        )
    session_indexes = {index["name"] for index in sa.inspect(bind).get_indexes("user_sessions")}
    if "ix_user_sessions_token_hash" not in session_indexes:
        op.create_index("ix_user_sessions_token_hash", "user_sessions", ["token_hash"], unique=True)
    if "ix_user_sessions_user_id" not in session_indexes:
        op.create_index("ix_user_sessions_user_id", "user_sessions", ["user_id"])

    for table_name in ("experiments", "agent_executions", "safety_results"):
        columns = {column["name"] for column in sa.inspect(bind).get_columns(table_name)}
        indexes = {index["name"] for index in sa.inspect(bind).get_indexes(table_name)}
        if "owner_id" in columns:
            continue
        with op.batch_alter_table(table_name) as batch:
            batch.add_column(sa.Column("owner_id", sa.Integer(), nullable=True))
            batch.create_index(f"ix_{table_name}_owner_id", ["owner_id"])
            batch.create_foreign_key(
                f"fk_{table_name}_owner_id",
                "users",
                ["owner_id"],
                ["id"],
                ondelete="SET NULL",
            )


def downgrade() -> None:
    with op.batch_alter_table("safety_results") as batch:
        batch.drop_constraint("fk_safety_results_owner_id", type_="foreignkey")
        batch.drop_index("ix_safety_results_owner_id")
        batch.drop_column("owner_id")
    with op.batch_alter_table("agent_executions") as batch:
        batch.drop_constraint("fk_agent_executions_owner_id", type_="foreignkey")
        batch.drop_index("ix_agent_executions_owner_id")
        batch.drop_column("owner_id")
    with op.batch_alter_table("experiments") as batch:
        batch.drop_constraint("fk_experiments_owner_id", type_="foreignkey")
        batch.drop_index("ix_experiments_owner_id")
        batch.drop_column("owner_id")
    op.drop_index("ix_user_sessions_user_id", table_name="user_sessions")
    op.drop_index("ix_user_sessions_token_hash", table_name="user_sessions")
    op.drop_table("user_sessions")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
