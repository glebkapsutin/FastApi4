"""add description column to products

Revision ID: 0002_add_description_to_products
Revises: 0001_create_products_table
Create Date: 2026-04-29
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '0002_add_description_to_products'
down_revision: Union[str, Sequence[str], None] = '0001_create_products_table'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'products',
        sa.Column(
            'description',
            sa.String(length=500),
            nullable=False,
            server_default='Added by migration',
        ),
    )


def downgrade() -> None:
    op.drop_column('products', 'description')
