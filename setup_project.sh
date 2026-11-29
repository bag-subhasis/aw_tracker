echo "🚀 Setting up Aboard Works Tracker project..."

# Create directory structure
mkdir -p migrations/versions
mkdir -p uploads
mkdir -p logs
mkdir -p config
mkdir -p core
mkdir -p apps/users

# Create __init__.py files
touch migrations/__init__.py
touch config/__init__.py
touch core/__init__.py
touch apps/__init__.py
touch apps/users/__init__.py

# Create alembic.ini if it doesn't exist
if [ ! -f "alembic.ini" ]; then
    echo "Creating alembic.ini..."
    cat > alembic.ini << 'EOF'
[alembic]
script_location = migrations
prepend_sys_path = .
version_path_separator = os
sqlalchemy.url = postgresql://postgres:postgres@db:5432/abordworks_tracker

[post_write_hooks]

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
EOF
fi

# Set permissions
chmod +x setup_project.sh
chmod -R 755 uploads logs

echo "✅ Project structure created successfully!"
echo ""
echo "Files created:"
echo "- alembic.ini"
echo "- migrations/ directory"
echo "- uploads/ and logs/ directories"
echo "- All necessary __init__.py files"
echo ""
echo "Next steps:"
echo "1. docker-compose down -v"
echo "2. docker-compose build --no-cache"
echo "3. docker-compose up"