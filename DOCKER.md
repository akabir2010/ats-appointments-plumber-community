# Docker Setup Guide

## Prerequisites
- Docker Desktop installed and running
- Docker Compose (included with Docker Desktop)

## Quick Start

### 1. Build and Start All Services
```bash
docker-compose up --build
```

This will start:
- PostgreSQL database on port 5432
- Backend API on port 5000
- Frontend app on port 3000

### 2. Initialize Database
After services are running, in a new terminal:
```bash
# Create admin user
docker-compose exec backend python create_admin.py
```

**Note**: The database and tables are automatically initialized when the backend container starts.

**For Existing Databases Only**: If you're upgrading from a previous version without the comments feature, run:
```bash
docker-compose exec backend python add_comments_column.py
```

### 3. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Database**: localhost:5432

## Docker Commands

### Start Services (Background)
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### Stop and Remove Volumes (Reset Database)
```bash
docker-compose down -v
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Restart a Service
```bash
docker-compose restart backend
docker-compose restart frontend
```

### Execute Commands in Containers
```bash
# Backend shell
docker-compose exec backend /bin/sh

# Run Python scripts
docker-compose exec backend python manage_admins.py

# Database shell
docker-compose exec postgres psql -U postgres -d plumber_booking
```

### Rebuild After Code Changes
```bash
# Rebuild all services
docker-compose up --build

# Rebuild specific service
docker-compose up --build backend
```

## Development Workflow

### Backend Development
The backend directory is mounted as a volume, so code changes are reflected immediately without rebuilding.

```bash
# Watch logs
docker-compose logs -f backend
```

### Frontend Development
For development, you may prefer to run frontend locally:
```bash
# Stop frontend container
docker-compose stop frontend

# Run locally
cd frontend
npm start
```

Update API URL in frontend to `http://localhost:5000` if needed.

## Production Build

### Build Production Images
```bash
docker-compose -f docker-compose.prod.yml build
```

### Environment Variables
Create a `.env` file in the root directory:
```env
POSTGRES_DB=plumber_booking
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
DATABASE_URL=postgresql://postgres:your_secure_password@postgres:5432/plumber_booking
SECRET_KEY=your_secret_key_for_jwt
FLASK_ENV=production
```

## Troubleshooting

### Port Already in Use
```bash
# Stop existing containers
docker-compose down

# Check what's using the port
# Windows
netstat -ano | findstr :5000
netstat -ano | findstr :3000

# Kill the process or change ports in docker-compose.yml
```

### Database Connection Issues
```bash
# Check postgres is healthy
docker-compose ps

# View postgres logs
docker-compose logs postgres

# Restart postgres
docker-compose restart postgres
```

### Reset Everything
```bash
# Stop and remove all containers, networks, and volumes
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Start fresh
docker-compose up --build
```

### Container Won't Start
```bash
# Check container logs
docker-compose logs backend

# Inspect container
docker inspect plumber_backend

# Shell into container to debug
docker-compose exec backend /bin/sh
```

## Database Backup and Restore

### Backup Database
```bash
docker-compose exec postgres pg_dump -U postgres plumber_booking > backup.sql
```

### Restore Database
```bash
docker-compose exec -T postgres psql -U postgres plumber_booking < backup.sql
```

## Database Migrations

The application automatically runs `init_db.py` on startup to create all tables with the latest schema.

### For Existing Databases
If you're upgrading an existing database that was created before certain features were added, you may need to run migration scripts manually:

```bash
# Add comments column to appointments (only needed for databases created before this feature)
docker-compose exec backend python add_comments_column.py
```

### Manual Database Initialization
If you need to recreate tables:
```bash
docker-compose exec backend python init_db.py
```

## Network Access

All containers are on the same Docker network:
- Backend can access Postgres at `postgres:5432`
- Frontend proxies API requests to `backend:5000`
- Host machine can access all services via `localhost`

## Volume Management

### List Volumes
```bash
docker volume ls
```

### Remove Unused Volumes
```bash
docker volume prune
```

### Inspect Volume
```bash
docker volume inspect simpleplumberbooking_postgres_data
```

## Tips

1. **Faster Rebuilds**: Only rebuild when dependencies change, not for code changes
2. **Logs**: Always check logs when debugging: `docker-compose logs -f`
3. **Clean State**: Use `docker-compose down -v` for a clean database state
4. **Resource Usage**: Monitor Docker Desktop resource usage in settings
5. **Development**: Mount volumes for hot-reloading during development
