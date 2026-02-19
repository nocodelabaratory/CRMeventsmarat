"""Initial migration - create all tables

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enums
    sa.Enum('admin', 'manager', 'executor', name='userrole').create(op.get_bind())
    sa.Enum('new', 'contact', 'call', 'deal_won', 'deal_lost', name='leadstatus').create(op.get_bind())
    sa.Enum('planning', 'active', 'completed', 'archived', name='projectstatus').create(op.get_bind())
    sa.Enum('todo', 'in_progress', 'done', 'report_submitted', name='taskstatus').create(op.get_bind())
    sa.Enum('individual', 'ip', 'legal', name='clienttype').create(op.get_bind())
    sa.Enum('wedding', 'corp', 'new_year', 'other', name='eventtype').create(op.get_bind())
    sa.Enum('reusable', 'consumable', name='inventorytype').create(op.get_bind())
    sa.Enum('rent', 'buy', name='estimatetype').create(op.get_bind())

    # Users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('admin', 'manager', 'executor', name='userrole'), nullable=True),
        sa.Column('avatar', sa.String(length=500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    # Leads table
    op.create_table('leads',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('client_name', sa.String(length=200), nullable=False),
        sa.Column('contact_info', sa.JSON(), nullable=True),
        sa.Column('source', sa.String(length=50), nullable=True),
        sa.Column('status', sa.Enum('new', 'contact', 'call', 'deal_won', 'deal_lost', name='leadstatus'), nullable=True),
        sa.Column('assigned_manager_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['assigned_manager_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_leads_id'), 'leads', ['id'], unique=False)

    # Lead messages table
    op.create_table('lead_messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lead_id', sa.Integer(), nullable=False),
        sa.Column('direction', sa.String(length=10), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('platform_message_id', sa.String(length=255), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_lead_messages_id'), 'lead_messages', ['id'], unique=False)

    # Projects table
    op.create_table('projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lead_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('client_type', sa.Enum('individual', 'ip', 'legal', name='clienttype'), nullable=True),
        sa.Column('event_type', sa.Enum('wedding', 'corp', 'new_year', 'other', name='eventtype'), nullable=True),
        sa.Column('location_address', sa.String(length=500), nullable=True),
        sa.Column('location_coords', sa.JSON(), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Enum('planning', 'active', 'completed', 'archived', name='projectstatus'), nullable=True),
        sa.Column('responsible_user_id', sa.Integer(), nullable=True),
        sa.Column('budget', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ),
        sa.ForeignKeyConstraint(['responsible_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_projects_id'), 'projects', ['id'], unique=False)

    # Project templates table
    op.create_table('project_templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('category_key', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('default_duration_days', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_project_templates_category_key'), 'project_templates', ['category_key'], unique=True)
    op.create_index(op.f('ix_project_templates_id'), 'project_templates', ['id'], unique=False)

    # Task templates table
    op.create_table('task_templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_template_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('days_before_event', sa.Integer(), nullable=True),
        sa.Column('required_report', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['project_template_id'], ['project_templates.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_task_templates_id'), 'task_templates', ['id'], unique=False)

    # Tasks table
    op.create_table('tasks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('deadline', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Enum('todo', 'in_progress', 'done', 'report_submitted', name='taskstatus'), nullable=True),
        sa.Column('executor_id', sa.Integer(), nullable=True),
        sa.Column('report_text', sa.Text(), nullable=True),
        sa.Column('report_files', sa.JSON(), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['executor_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_tasks_id'), 'tasks', ['id'], unique=False)

    # Inventory items table
    op.create_table('inventory_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('type', sa.Enum('reusable', 'consumable', name='inventorytype'), nullable=False),
        sa.Column('unit_price_rent', sa.Float(), nullable=True),
        sa.Column('unit_price_buy', sa.Float(), nullable=True),
        sa.Column('quantity_total', sa.Integer(), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_inventory_items_id'), 'inventory_items', ['id'], unique=False)

    # Inventory bookings table
    op.create_table('inventory_bookings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('item_id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('date_start', sa.Date(), nullable=False),
        sa.Column('date_end', sa.Date(), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['item_id'], ['inventory_items.id'], ),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_inventory_bookings_id'), 'inventory_bookings', ['id'], unique=False)

    # Estimates table
    op.create_table('estimates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('item_id', sa.Integer(), nullable=True),
        sa.Column('custom_name', sa.String(length=200), nullable=True),
        sa.Column('type', sa.Enum('rent', 'buy', name='estimatetype'), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=True),
        sa.Column('price_per_unit', sa.Float(), nullable=False),
        sa.Column('total_price', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['item_id'], ['inventory_items.id'], ),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_estimates_id'), 'estimates', ['id'], unique=False)

    # Document templates table
    op.create_table('doc_templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('category_filter', sa.JSON(), nullable=True),
        sa.Column('file_path_s3', sa.String(length=500), nullable=False),
        sa.Column('variables_schema', sa.JSON(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_doc_templates_id'), 'doc_templates', ['id'], unique=False)

    # Generated docs table
    op.create_table('generated_docs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('template_id', sa.Integer(), nullable=False),
        sa.Column('file_path_s3', sa.String(length=500), nullable=False),
        sa.Column('sent_via', sa.String(length=50), nullable=True),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['template_id'], ['doc_templates.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_generated_docs_id'), 'generated_docs', ['id'], unique=False)


def downgrade() -> None:
    op.drop_table('generated_docs')
    op.drop_table('doc_templates')
    op.drop_table('estimates')
    op.drop_table('inventory_bookings')
    op.drop_table('inventory_items')
    op.drop_table('tasks')
    op.drop_table('task_templates')
    op.drop_table('project_templates')
    op.drop_table('projects')
    op.drop_table('lead_messages')
    op.drop_table('leads')
    op.drop_table('users')

    # Drop enums
    sa.Enum(name='estimatetype').drop(op.get_bind())
    sa.Enum(name='inventorytype').drop(op.get_bind())
    sa.Enum(name='eventtype').drop(op.get_bind())
    sa.Enum(name='clienttype').drop(op.get_bind())
    sa.Enum(name='taskstatus').drop(op.get_bind())
    sa.Enum(name='projectstatus').drop(op.get_bind())
    sa.Enum(name='leadstatus').drop(op.get_bind())
    sa.Enum(name='userrole').drop(op.get_bind())
