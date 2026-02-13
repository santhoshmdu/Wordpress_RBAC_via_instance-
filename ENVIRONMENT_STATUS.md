# Environment Status & Setup Notes

**Status**: ✅ FIXED & STABLE
**Last Verified**: 2025-12-21

## 1. Fixes Applied
To resolve the login and startup issues, the following critical changes were made:

### Backend
*   **Database Connection**: Updated `backend/app/database.py` to explicitly enforce `utf8mb4` charset. This prevents errors when the container's default charset differs from the database's.
*   **Dependencies**: Added `deepdiff` to `backend/requirements.txt`. This library is required for the Delta Tracking system.

### Database / Infrastructure
*   **SQL Dump Cleanup**: The `infra/backup.sql` file was cleaned to remove explicit collation definitions (`COLLATE=utf8mb4_general_ci`). This allows tables to naturally inherit the MySQL container's default settings, resolving foreign key incompatibility errors.
*   **Container Rebuild**: The system was fully rebuilt (`docker-compose build`) to apply the new Python requirements.

## 2. Docker Services
*   **Frontend**: [http://localhost:5173](http://localhost:5173) (Running Vite)
*   **Backend API**: [http://localhost:8090](http://localhost:8090) (Running FastAPI)
*   **Database (MySQL)**: Port `3307` (External), `3306` (Internal)
*   **Adminer (DB UI)**: [http://localhost:8082](http://localhost:8082)
*   **WordPress**: [http://localhost:8081](http://localhost:8081)

## 3. Login Credentials
These users are pre-seeded and verified to work.

| Role | Email | Password |
|------|-------|----------|
| **Super Admin** | `super@example.com` | `SuperPass123!` |
| **Administrator** | `admin@example.com` | `AdminPass123!` |
| **Editor** | `editor@example.com` | `EditorPass123!` |
| **Default Admin**| `admin@company.com` | `password123` |

## 4. Useful Commands
*   **Start All**: `cd infra && docker-compose up -d`
*   **View Backend Logs**: `docker logs -f backend`
*   **Restart Backend**: `docker restart backend`
*   **Access DB CLI**: `docker exec -it db mysql -u root -ppassword rbac_db`
