"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2025-08-17

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('users',
        sa.Column('user_id', sa.BigInteger(), primary_key=True),
        sa.Column('username', sa.String(255)),
        sa.Column('first_name', sa.String(255)),
        sa.Column('last_name', sa.String(255)),
        sa.Column('referrer_id', sa.BigInteger()),
        sa.Column('stars_balance', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('created_at', sa.BigInteger(), nullable=False),
    )
    op.create_index('ix_users_referrer_id', 'users', ['referrer_id'])

    op.create_table('payments',
        sa.Column('id', sa.String(128), primary_key=True),
        sa.Column('user_id', sa.BigInteger(), nullable=False, index=True),
        sa.Column('currency', sa.String(8), nullable=False),
        sa.Column('total_amount', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.BigInteger(), nullable=False),
    )

    op.create_table('referrals',
        sa.Column('user_id', sa.BigInteger(), primary_key=True),
        sa.Column('referrer_id', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.BigInteger(), nullable=False),
    )
    op.create_index('ix_referrals_referrer_id', 'referrals', ['referrer_id'])

    op.create_table('purchases',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.BigInteger(), nullable=False, index=True),
        sa.Column('gift_id', sa.String(128), nullable=False),
        sa.Column('star_count', sa.BigInteger(), nullable=False),
        sa.Column('status', sa.String(16), nullable=False),
        sa.Column('created_at', sa.BigInteger(), nullable=False),
    )
    op.create_index('ix_purchases_user_id', 'purchases', ['user_id'])

    op.create_table('autobuy_settings',
        sa.Column('user_id', sa.BigInteger(), primary_key=True),
        sa.Column('enabled', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('price_cap', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('max_per_drop', sa.Integer(), server_default='1', nullable=False),
        sa.Column('per_hour_limit', sa.Integer(), server_default='10', nullable=False),
        sa.Column('per_day_limit', sa.Integer(), server_default='50', nullable=False),
    )

    op.create_table('seen_gifts',
        sa.Column('gift_id', sa.String(128), primary_key=True),
        sa.Column('star_count', sa.BigInteger(), nullable=False),
        sa.Column('first_seen_at', sa.BigInteger(), nullable=False),
    )

    op.create_table('business_settings',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('business_connection_id', sa.String(128)),
        sa.Column('auto_upgrade_enabled', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('max_upgrade_price_stars', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('keep_original_details', sa.Boolean(), server_default='1', nullable=False),
        sa.Column('last_run_at', sa.BigInteger()),
    )

def downgrade():
    op.drop_table('business_settings')
    op.drop_table('seen_gifts')
    op.drop_table('autobuy_settings')
    op.drop_index('ix_purchases_user_id', table_name='purchases')
    op.drop_table('purchases')
    op.drop_index('ix_referrals_referrer_id', table_name='referrals')
    op.drop_table('referrals')
    op.drop_table('payments')
    op.drop_index('ix_users_referrer_id', table_name='users')
    op.drop_table('users')
