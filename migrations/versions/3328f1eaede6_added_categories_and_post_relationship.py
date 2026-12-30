
"""added categories and post relationship

Revision ID: 3328f1eaede6
Revises: 352aa0855dd1
"""

from alembic import op
import sqlalchemy as sa


revision = '3328f1eaede6'
down_revision = '352aa0855dd1'
branch_labels = None
depends_on = None


def upgrade():

    # 1. Create categories table first
    op.create_table(
        'categories',
        sa.Column('category_id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False, unique=True),
        sa.Column('slug', sa.String(100), nullable=False, unique=True)
    )

    # 2. Add category_id to posts
    op.add_column(
        'posts',
        sa.Column('category_id', sa.Integer(), nullable=True)
    )

    # 3. Create foreign key
    op.create_foreign_key(
        'fk_posts_category_id_categories',
        'posts',
        'categories',
        ['category_id'],
        ['category_id']
    )


def downgrade():

    op.drop_constraint(
        'fk_posts_category_id_categories',
        'posts',
        type_='foreignkey'
    )

    op.drop_column('posts', 'category_id')

    op.drop_table('categories')
