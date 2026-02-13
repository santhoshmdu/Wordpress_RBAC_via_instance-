<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React_19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/WordPress-21759B?style=for-the-badge&logo=wordpress&logoColor=white" alt="WordPress" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/MySQL_8-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Traefik-24A1C1?style=for-the-badge&logo=traefikproxy&logoColor=white" alt="Traefik" />
  <img src="https://img.shields.io/badge/Python_3.9-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
</p>

<h1 align="center">🔐 RBAC — Multi-Instance Content Governance System</h1>

<p align="center">
  <strong>A full-stack Role-Based Access Control platform for managing WordPress content across isolated user workspaces with a strict promotion pipeline, granular permissions, and complete audit trails.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0-blue?style=flat-square" alt="Version" />
  <img src="https://img.shields.io/badge/license-Private-red?style=flat-square" alt="License" />
  <img src="https://img.shields.io/badge/status-Stable-brightgreen?style=flat-square" alt="Status" />
</p>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [API Reference](#-api-reference)
- [Role & Privilege Hierarchy](#-role--privilege-hierarchy)
- [Content Governance Workflow](#-content-governance-workflow)
- [WordPress Integration](#-wordpress-integration)
- [Testing](#-testing)
- [Useful Commands](#-useful-commands)
- [Screenshots](#-screenshots)
- [Contributing](#-contributing)

---

## 🌟 Overview

The **RBAC Multi-Instance Content Governance System** provides a secure, auditable, and controlled environment for managing WordPress content across multiple user workspaces. It enforces a strict promotion pipeline governed by a central administrative authority.

Each content editor receives an **isolated, sandboxed WordPress instance** (database-per-user). Changes are tracked as **Deltas**, bundled into **Snapshots**, and promoted through a controlled pipeline:

```
Draft  →  Review  →  Approved  →  Staging  →  Live (Production)
```

Every action is logged and traceable to a specific user, ensuring **full auditability** across the entire content lifecycle.

---

## ✨ Key Features

| Feature | Description |
|:--------|:------------|
| 🔑 **Granular RBAC** | Fine-grained `resource.action` privileges (e.g., `content.promote_to_live`, `user.delete`) assigned to roles |
| 🏗️ **Isolated Workspaces** | Each editor gets a private MySQL database cloned from a master template |
| 📝 **Delta Tracking** | Every WordPress content change is captured as a trackable, reviewable delta |
| 📦 **Snapshot Engine** | Approved deltas are bundled into snapshots for atomic promotion |
| 🚀 **Promotion Pipeline** | Multi-stage content promotion from user workspace → staging → production |
| 🔒 **JWT + MFA Authentication** | OAuth2 bearer tokens with optional TOTP-based multi-factor authentication |
| 🔗 **WordPress SSO** | Seamless Single Sign-On from the admin panel to WordPress via short-lived tokens |
| 📊 **Dashboard Analytics** | Role-filtered overview with pending deltas, instance stats, and recent activity |
| 🛡️ **Security Policies** | Configurable password policies, IP allow/deny lists, rate limiting, and account lockout |
| 📋 **Audit Logging** | Complete event logging with actor, resource, action, and metadata |
| 🐳 **Dockerized Infrastructure** | Full Docker Compose stack with Traefik reverse proxy, MySQL, WordPress, and Adminer |
| 🔄 **Cross-Instance Sync** | Push content from the main instance to all user workspaces with conflict detection |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                               USER INTERFACE                                    │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │           React Admin Panel (Vite, Port 5173)                           │   │
│   │  • Login / Logout (JWT)          • Dashboard (Role-based views)         │   │
│   │  • User/Role/Privilege Mgmt      • Delta Review & Approval             │   │
│   │  • Snapshot & Promotion Mgmt     • WordPress Workspace Launcher        │   │
│   └───────────────────────────────────┬─────────────────────────────────────┘   │
│                                       │ HTTP (REST API)                         │
│                                       ▼                                         │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │           FastAPI Backend (Python 3.9, Port 8001)                       │   │
│   │  • /auth    — JWT, SSO, MFA       • /users, /roles — RBAC Management   │   │
│   │  • /instances — Provisioning      • /deltas — Change Tracking          │   │
│   │  • /snapshots — Bundling          • /promotions — Deployment           │   │
│   │  • /sync   — Synchronization     • /security — IP Policies            │   │
│   │  • /audit  — Event Logging       • /workspace — User WP Launch        │   │
│   └─────────────────────┬────────────────────────────┬──────────────────────┘   │
│                         │ SQLAlchemy ORM             │ PyMySQL Direct           │
│                         ▼                            ▼                          │
│   ┌────────────────────────────┐   ┌────────────────────────────────────────┐   │
│   │     SQLite (sql_app.db)    │   │         MySQL 8.0 (Multi-Tenant)       │   │
│   │  • Users, Roles, Privileges│   │  • rbac_db          (Main/Seed)       │   │
│   │  • Instances Metadata      │   │  • rbac_db_superadmin                 │   │
│   │  • Deltas, Snapshots       │   │  • rbac_db_u1, rbac_db_u2, ...       │   │
│   │  • Audit Logs              │   │  (Each = full WordPress tables)       │   │
│   └────────────────────────────┘   └────────────────────────────────────────┘   │
│                                       ▲ DB Connection per Request              │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │            WordPress Docker Container (Port 8081)                       │   │
│   │  • Shared PHP Codebase (/wordpress)                                     │   │
│   │  • RBAC Integration MU-Plugin (SSO, Lockdown, Sync, Instance Router)   │   │
│   │  • Dynamic DB Switching based on URL (/user1, /user2, /superadmin)     │   │
│   └─────────────────────────────────────────────────────────────────────────┘   │
│                                                                                 │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │               Traefik Reverse Proxy (Port 80 / 8080 Dashboard)         │   │
│   │  • Routes /api, /auth, /users, /roles, etc. → Backend                  │   │
│   │  • Routes /main-test, /wp-* → WordPress                                │   │
│   │  • Routes everything else → Frontend                                   │   │
│   └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🛠 Tech Stack

| Layer | Technology | Purpose |
|:------|:-----------|:--------|
| **Backend API** | Python 3.9, FastAPI, Uvicorn | REST API server with auto-generated OpenAPI docs |
| **ORM** | SQLAlchemy | Object-relational mapping for SQLite governance DB |
| **MySQL Client** | PyMySQL | Direct connections to per-tenant WordPress databases |
| **Authentication** | python-jose (JWT), passlib (bcrypt), pyotp (TOTP) | Token-based auth with optional MFA |
| **Frontend** | React 19, Vite 7, React Router 7 | Single-page admin panel |
| **HTTP Client** | Axios | Frontend-to-backend API communication |
| **CMS** | WordPress 6.x (PHP 8.x) | Content management in isolated instances |
| **Database** | SQLite (governance) + MySQL 8.0 (CMS multi-tenant) | Dual-database architecture |
| **Reverse Proxy** | Traefik v2.10 | Intelligent request routing between services |
| **Containers** | Docker, Docker Compose | Full-stack containerized deployment |
| **DB Admin** | Adminer | Web-based MySQL administration |
| **CI/CD** | GitHub Actions | Build, test, and deploy pipeline |
| **Content VCS** | Git | Version control for content governance |

---

## 📁 Project Structure

```
RBAC/
├── 📂 admin-panel/                  # React Frontend (Vite)
│   ├── 📂 src/
│   │   ├── 📂 api/                  # API client modules
│   │   │   ├── auth.js              # Authentication API calls
│   │   │   ├── client.js            # Axios instance & interceptors
│   │   │   ├── dashboard.js         # Dashboard statistics API
│   │   │   ├── deltas.js            # Delta management API
│   │   │   ├── instances.js         # Instance management API
│   │   │   ├── promotions.js        # Promotion workflow API
│   │   │   ├── roles.js             # Role CRUD API
│   │   │   ├── snapshots.js         # Snapshot management API
│   │   │   ├── users.js             # User CRUD API
│   │   │   └── workspace.js         # Workspace provisioning API
│   │   ├── 📂 components/           # Reusable UI components
│   │   ├── 📂 context/              # React context providers (Auth)
│   │   ├── 📂 pages/                # Page-level components
│   │   │   ├── 📂 Audit/            # Audit log viewer
│   │   │   ├── 📂 Deltas/           # Delta review & approval
│   │   │   ├── 📂 Instances/        # Instance management
│   │   │   ├── 📂 Promotions/       # Promotion workflow UI
│   │   │   ├── 📂 Roles/            # Role & privilege management
│   │   │   ├── 📂 Security/         # Security policies
│   │   │   ├── 📂 Snapshots/        # Snapshot bundling
│   │   │   ├── 📂 Users/            # User management
│   │   │   ├── Dashboard.jsx        # Main dashboard
│   │   │   └── Login.jsx            # Authentication page
│   │   ├── App.jsx                  # Root component & routing
│   │   └── main.jsx                 # Application entry point
│   ├── Dockerfile                   # Frontend container definition
│   ├── package.json                 # Node.js dependencies
│   └── vite.config.js               # Vite configuration
│
├── 📂 backend/                      # FastAPI Backend (Python)
│   ├── 📂 app/
│   │   ├── 📂 api/                  # API route handlers
│   │   │   ├── auth.py              # Authentication & SSO endpoints
│   │   │   ├── users.py             # User CRUD endpoints
│   │   │   ├── roles.py             # Role management endpoints
│   │   │   ├── instances.py         # Instance provisioning endpoints
│   │   │   ├── workspace.py         # Workspace launch & status
│   │   │   ├── deltas.py            # Delta tracking endpoints
│   │   │   ├── snapshots.py         # Snapshot management endpoints
│   │   │   ├── promotions.py        # Promotion pipeline endpoints
│   │   │   ├── sync.py              # Cross-instance sync endpoints
│   │   │   ├── dashboard.py         # Dashboard analytics endpoints
│   │   │   ├── security.py          # Security policy endpoints
│   │   │   ├── audit.py             # Audit log endpoints
│   │   │   ├── editor.py            # Editor-specific endpoints
│   │   │   ├── admin.py             # Admin-specific endpoints
│   │   │   └── superadmin.py        # Super Admin endpoints
│   │   ├── 📂 models/               # SQLAlchemy ORM models
│   │   │   ├── users.py             # User, Role, Privilege, SuperAdmin
│   │   │   ├── instance.py          # Instance metadata
│   │   │   ├── delta.py             # Delta tracking model
│   │   │   ├── snapshot.py          # Snapshot & promotion models
│   │   │   ├── content.py           # Content governance model
│   │   │   └── audit.py             # Audit log model
│   │   ├── 📂 services/             # Business logic layer
│   │   │   ├── init_service.py      # Database seeding & initialization
│   │   │   ├── workspace_service.py # Workspace provisioning logic
│   │   │   ├── instance_service.py  # Instance lifecycle management
│   │   │   ├── delta_service.py     # Delta CRUD operations
│   │   │   ├── sync_service.py      # Cross-instance synchronization
│   │   │   ├── audit_service.py     # Audit event logging
│   │   │   ├── token_service.py     # JWT & SSO token management
│   │   │   ├── workflow.py          # Promotion workflow orchestration
│   │   │   ├── snapshot_builder.py  # Snapshot creation logic
│   │   │   ├── 📂 delta_tracker/    # Advanced delta detection engine
│   │   │   ├── 📂 snapshot_engine/  # Snapshot processing engine
│   │   │   └── 📂 promotion_controller/ # Promotion orchestration
│   │   ├── 📂 schemas/              # Pydantic request/response schemas
│   │   ├── 📂 core/                 # Core utilities (config, security)
│   │   ├── database.py              # DB connection & session management
│   │   ├── crud.py                  # Generic CRUD operations
│   │   ├── schemas.py               # Main Pydantic schemas
│   │   └── main.py                  # FastAPI app entry point
│   ├── Dockerfile                   # Backend container definition
│   ├── requirements.txt             # Python dependencies
│   └── *.py                         # Utility & verification scripts
│
├── 📂 infra/                        # Infrastructure & DevOps
│   ├── docker-compose.yml           # Multi-service orchestration
│   ├── ci-pipeline.yml              # GitHub Actions CI/CD pipeline
│   ├── backup.sql                   # MySQL seed data / schema dump
│   ├── 📂 config/                   # WordPress config overrides
│   └── 📂 mysql_data/               # Persistent MySQL data volume
│
├── 📂 wordpress/                    # WordPress core files
│   └── 📂 wp-content/
│       └── 📂 plugins/
│           └── 📂 wp-rbac-integration/  # Custom RBAC integration plugin
│
├── 📂 runtime/                      # Runtime configurations
│   └── 📂 wordpress/
│       └── 📂 mu-plugins/           # Must-Use WordPress plugins
│           ├── instance-router.php  # Dynamic DB switching by URL path
│           ├── lockdown.php         # Capability restrictions per role
│           ├── rbac-sso.php         # SSO token validation & auto-login
│           └── smart-sync.php       # Content sync status tracking
│
├── 📂 scripts/                      # Maintenance & debug scripts
├── 📂 tests/                        # Integration & API test suites
├── 📂 snapshots/                    # Snapshot JSON files storage
│
├── SRS_DOCUMENT.md                  # Software Requirements Specification
├── ENVIRONMENT_STATUS.md            # Environment setup & fix notes
├── SYSTEM_TEST_REPORT.md            # System verification results
├── .gitignore                       # Git ignore rules
└── README.md                        # ← You are here
```

---

## 🚀 Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (with Docker Compose)
- [Git](https://git-scm.com/)
- (Optional for local dev) [Node.js 20+](https://nodejs.org/), [Python 3.9+](https://www.python.org/)

### Quick Start with Docker

```bash
# 1. Clone the repository
git clone <repository-url>
cd RBAC

# 2. Start all services
cd infra
docker-compose up -d

# 3. Wait for services to initialize (~30 seconds for MySQL to seed)
docker logs -f backend   # Watch for "Application startup complete"

# 4. Access the application
#    Admin Panel:  http://localhost:5173
#    Backend API:  http://localhost:8001
#    API Docs:     http://localhost:8001/docs
#    WordPress:    http://localhost:8081
#    Adminer:      http://localhost:8082
#    Traefik:      http://localhost:8080
```

### Local Development (Without Docker)

#### Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload --port 8001
```

#### Frontend
```bash
cd admin-panel

# Install dependencies
npm install

# Start development server
npm run dev
```

---

## 🔐 Default Credentials

> ⚠️ **For development/testing only.** Change all credentials before deploying to production.

| Role | Email | Password | WordPress URL |
|:-----|:------|:---------|:--------------|
| **Super Admin** | `super@example.com` | `SuperPass123!` | `http://localhost:8081/u-super/` |
| **Super Admin** | `admin@company.com` | `password123` | `http://localhost:8081/u-company-admin/` |
| **Administrator** | `admin@example.com` | `AdminPass123!` | `http://localhost:8081/u-admin/` |
| **Editor** | `editor@example.com` | `EditorPass123!` | `http://localhost:8081/u-editor/` |
| **Author** | `author@example.com` | `AuthorPass123!` | `http://localhost:8081/u-author/` |
| **Contributor** | `contributor@example.com` | `ContributorPass123!` | `http://localhost:8081/u-contributor/` |
| **Subscriber** | `subscriber@example.com` | `SubscriberPass123!` | `http://localhost:8081/u-subscriber/` |
| **Viewer** | `viewer@example.com` | `ViewerPass123!` | `http://localhost:8081/u-viewer/` |

**WordPress Direct Login:** Username `admin` / Password `12345`

---

## ⚙️ Environment Variables

### Backend (FastAPI)

| Variable | Description | Default |
|:---------|:------------|:--------|
| `SECRET_KEY` | JWT signing secret | `supersecretkey` |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token TTL in minutes | `30` |
| `DATABASE_URL` | SQLAlchemy connection string | `sqlite:///./sql_app.db` |
| `DB_HOST` | MySQL host for WordPress DBs | `localhost` / `db` |
| `DB_USER` | MySQL username | `root` |
| `DB_PASSWORD` | MySQL password | `password` |
| `DB_PORT` | MySQL port | `3306` |
| `SNAPSHOT_DIR` | Path to snapshot storage | `/app/snapshots` |
| `CMS_NETWORK` | Docker network name | `rbac_cms_network` |
| `WORDPRESS_URL` | WordPress internal URL | `http://wordpress:80` |

### Frontend (React/Vite)

| Variable | Description | Default |
|:---------|:------------|:--------|
| `VITE_API_URL` | Backend API base URL | `http://localhost:8001` |

---

## 📡 API Reference

The FastAPI backend provides auto-generated interactive documentation at:
- **Swagger UI:** `http://localhost:8001/docs`
- **ReDoc:** `http://localhost:8001/redoc`

### Endpoint Groups

| Group | Prefix | Description | Key Privilege(s) |
|:------|:-------|:------------|:-----------------|
| **Auth** | `/auth` | Login, register, MFA, SSO, password reset | Public / Authenticated |
| **Users** | `/users` | CRUD user accounts, assign roles | `user.view`, `user.create`, `user.update`, `user.delete` |
| **Roles** | `/roles` | CRUD roles, assign privileges | `role.view`, `role.create`, `role.update`, `role.delete` |
| **Instances** | `/instances` | List, provision, manage CMS instances | `instance.view`, `instance.create`, `instance.manage` |
| **Workspace** | `/workspace` | Personal workspace status, provision, launch, stop | `workspace.launch_own` |
| **Deltas** | `/deltas` | List, review, approve/reject content changes | `content.review`, `content.approve` |
| **Snapshots** | `/snapshots` | Bundle approved deltas, manage snapshot lifecycle | `content.promote_to_staging` |
| **Promotions** | `/promotions` | Promote snapshots to staging/production | `content.promote_to_live` |
| **Sync** | `/sync` | Push content from main to user workspaces | `workspace.manage_all` |
| **Dashboard** | `/dashboard` | Aggregated statistics and activity feed | Authenticated (role-filtered) |
| **Security** | `/security` | Password policies, IP rules, rate limits | `security.view`, `security.update` |
| **Audit** | `/audit` | Searchable system event logs | `audit.read`, `audit.read_all` |

---

## 👥 Role & Privilege Hierarchy

```
┌───────────────────────────────────────────────────────────────────────────┐
│                            SUPER ADMIN                                    │
│   • system.*                    (All system settings)                     │
│   • user.*                      (Full user management)                   │
│   • role.*                      (Manage roles & privileges)              │
│   • content.promote_to_live     (Deploy to production)                   │
│   • audit.read_all              (View all audit logs)                    │
│   • workspace.manage_all        (Stop/suspend any workspace)             │
└───────────────────────────────────┬───────────────────────────────────────┘
                                    │  inherits
                                    ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                              ADMIN                                        │
│   • user.view, user.create, user.update                                  │
│   • content.review              (View pending deltas)                    │
│   • content.approve / reject    (Approve/Reject deltas)                  │
│   • audit.read_own_org          (Scoped audit logs)                      │
└───────────────────────────────────┬───────────────────────────────────────┘
                                    │  inherits
                                    ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                              EDITOR                                       │
│   • content.create              (Create posts/pages)                     │
│   • content.update_own          (Edit own content)                       │
│   • content.submit_for_review   (Submit deltas for review)               │
│   • workspace.launch_own        (Access own WP instance)                 │
└───────────────────────────────────────────────────────────────────────────┘
```

### Full Privilege Reference

<details>
<summary>📋 Click to expand all 22 privileges</summary>

| Resource | Action | Code |
|:---------|:-------|:-----|
| Content | Create | `content.create` |
| Content | Update Own | `content.update_own` |
| Content | Delete Own | `content.delete_own` |
| Content | Submit for Review | `content.submit_for_review` |
| Content | View All | `content.view_all` |
| Content | Review | `content.review` |
| Content | Approve | `content.approve` |
| Content | Reject | `content.reject` |
| Content | Promote to Staging | `content.promote_to_staging` |
| Content | Promote to Live | `content.promote_to_live` |
| User | View | `user.view` |
| User | Create | `user.create` |
| User | Update | `user.update` |
| User | Delete | `user.delete` |
| Role | View | `role.view` |
| Role | Create | `role.create` |
| Role | Update | `role.update` |
| Role | Delete | `role.delete` |
| Role | Assign | `role.assign` |
| Instance | View | `instance.view` |
| Instance | Create | `instance.create` |
| Instance | Manage | `instance.manage` |
| Workspace | Launch Own | `workspace.launch_own` |
| Workspace | Manage All | `workspace.manage_all` |
| Security | View | `security.view` |
| Security | Update | `security.update` |
| Audit | Read | `audit.read` |
| Audit | Read All | `audit.read_all` |

</details>

---

## 📝 Content Governance Workflow

The system enforces a strict, multi-stage content promotion pipeline:

```
 ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
 │   📝 DRAFT   │────▶│  🔍 REVIEW   │────▶│  ✅ APPROVED │────▶│  📦 SNAPSHOT │────▶│  🚀 LIVE     │
 │              │     │              │     │              │     │   (Bundled)  │     │ (Production) │
 │  Editor      │     │  Admin       │     │  Admin       │     │  Super Admin │     │  Super Admin │
 │  creates     │     │  reviews     │     │  approves    │     │  bundles &   │     │  promotes    │
 │  content     │     │  deltas      │     │  deltas      │     │  stages      │     │  to live     │
 └──────────────┘     └──────┬───────┘     └──────────────┘     └──────────────┘     └──────────────┘
                             │
                             ▼
                      ┌──────────────┐
                      │  ❌ REJECTED │
                      │  (Back to    │
                      │   Draft)     │
                      └──────────────┘
```

### Workflow Steps

1. **Editor** creates/edits content in their isolated WordPress workspace
2. The **Delta Tracker** MU-plugin automatically captures all changes as Deltas
3. **Admin** reviews pending Deltas, approving or rejecting each one
4. **Super Admin** bundles approved Deltas into a **Snapshot**
5. **Super Admin** promotes the Snapshot through staging to **Production**
6. The **Sync Service** can push updates from main to all user workspaces

---

## 🔌 WordPress Integration

The system integrates with WordPress through **4 Must-Use (MU) plugins**:

| Plugin | File | Purpose |
|:-------|:-----|:--------|
| **Instance Router** | `instance-router.php` | Dynamically switches the WordPress database based on the URL path (`/u-editor/`, `/u-admin/`, etc.) |
| **RBAC SSO** | `rbac-sso.php` | Validates SSO tokens from the admin panel and auto-logs users into WordPress |
| **Lockdown** | `lockdown.php` | Restricts WordPress capabilities based on RBAC roles — prevents unauthorized admin access |
| **Smart Sync** | `smart-sync.php` | Tracks content sync status between user workspaces and the main instance, detects conflicts |

Additionally, a **wp-rbac-integration** plugin in `wordpress/wp-content/plugins/` provides the full delta tracking and API communication layer.

### Database-per-User Architecture

```
MySQL Server
├── rbac_db                 ← Main / Seed database
├── rbac_db_superadmin      ← Super Admin's workspace
├── rbac_db_u_editor1       ← Editor 1's isolated workspace
├── rbac_db_u_editor2       ← Editor 2's isolated workspace
├── rbac_db_u_author1       ← Author 1's isolated workspace
└── ...                     ← Auto-provisioned per user
```

Each database contains the **full WordPress schema** (  `wp_posts`, `wp_postmeta`, `wp_users`, `wp_options`, etc.) plus custom RBAC tables (`wp_rbac_sync_status`, `wp_rbac_sync_log`).

---

## 🧪 Testing

The project includes comprehensive test suites in the `tests/` directory:

```bash
# Run all tests
cd tests

# Individual test suites
python test_user_crud.py              # User CRUD operations
python test_editor_workflow.py        # Editor content workflow
python test_instances_deltas.py       # Instance & delta management
python test_snapshots_promotions.py   # Snapshot & promotion pipeline
python test_sync_api.py              # Cross-instance sync
python test_workspace_api.py         # Workspace provisioning
python system_verification.py        # Full system verification
```

### Backend Utility Scripts

```bash
cd backend

python seeder.py                     # Seed database with sample data
python setup_privileges.py           # Initialize all privileges
python create_sample_users.py        # Create sample user accounts
python verify_full_stack.py          # Verify full-stack integration
python verify_privileges.py          # Verify privilege assignments
```

---

## 🛠 Useful Commands

### Docker Management

```bash
cd infra

# Start all services
docker-compose up -d

# View logs
docker logs -f backend              # Backend logs
docker logs -f admin-panel           # Frontend logs
docker logs -f wordpress             # WordPress logs
docker logs -f db                    # MySQL logs

# Restart a service
docker restart backend
docker restart admin-panel

# Rebuild and restart
docker-compose build
docker-compose up -d --force-recreate

# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ destroys data)
docker-compose down -v
```

### Database Access

```bash
# Access MySQL CLI
docker exec -it db mysql -u root -ppassword rbac_db

# Access Adminer (Web UI)
# Navigate to http://localhost:8082
# Server: db | Username: root | Password: password | Database: rbac_db
```

---

## 📐 Docker Services Map

| Service | Container | Internal Port | External Port | URL |
|:--------|:----------|:-------------|:-------------|:----|
| **Traefik** | `traefik` | 80 / 8080 | 80 / 8080 | `http://localhost:8080` (dashboard) |
| **MySQL** | `db` | 3306 | 3307 | — |
| **Adminer** | `adminer` | 8080 | 8082 | `http://localhost:8082` |
| **WordPress** | `wordpress` | 80 | 8081 | `http://localhost:8081` |
| **Backend** | `backend` | 8000 | 8001 | `http://localhost:8001` |
| **Frontend** | `admin-panel` | 5173 | 5173 | `http://localhost:5173` |

---

## 🤝 Contributing

1. **Fork** the repository
2. Create a **feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'feat: add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. Open a **Pull Request**

### Commit Convention

| Prefix | Usage |
|:-------|:------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation updates |
| `refactor:` | Code refactoring |
| `test:` | Test additions/updates |
| `chore:` | Maintenance tasks |
| `infra:` | Infrastructure changes |

---

## 📄 Documentation

| Document | Description |
|:---------|:------------|
| [`SRS_DOCUMENT.md`](./SRS_DOCUMENT.md) | Full Software Requirements Specification with ERD, API spec, and security architecture |
| [`ENVIRONMENT_STATUS.md`](./ENVIRONMENT_STATUS.md) | Environment setup notes, applied fixes, and service URLs |
| [`SYSTEM_TEST_REPORT.md`](./SYSTEM_TEST_REPORT.md) | System verification test results |

---

<p align="center">
  <sub>Built with ❤️ using FastAPI, React, WordPress, and Docker</sub>
</p>
