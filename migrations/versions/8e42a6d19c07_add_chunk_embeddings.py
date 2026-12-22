"""add chunk embeddings

Revision ID: 8e42a6d19c07
Revises: 5b1f0c7d2a94
Create Date: 2026-12-22

"""
from typing import Sequence, Union

from alembic import op
from pgvector.sqlalchemy import Vector
import sqlalchemy as sa


revision: str = '8e42a6d19c07'
down_revision: Union[str, Sequence[str], None] = '5b1f0c7d2a94'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    op.create_table(
        'chunk_embeddings',
        sa.Column('chunk_id', sa.Integer(), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('vector', Vector(1536), nullable=False),
        sa.ForeignKeyConstraint(['chunk_id'], ['document_chunks.id']),
        sa.PrimaryKeyConstraint('chunk_id', 'model'),
    )


def downgrade() -> None:
    # Keep the extension: it may have existed before this migration.
    op.drop_table('chunk_embeddings')
