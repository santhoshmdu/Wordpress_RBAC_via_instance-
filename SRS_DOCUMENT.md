# Software Requirements Specification (SRS)

## RBAC Multi-Instance Content Governance System
**Version:** 1.0
**Date:** December 22, 2024

---

## Table of Contents
1.  [Introduction](#1-introduction)
2.  [System Overview](#2-system-overview)
3.  [Functional Requirements](#3-functional-requirements)
4.  [Non-Functional Requirements](#4-non-functional-requirements)
5.  [Data Model & ERD](#5-data-model--erd)
6.  [Security Architecture](#6-security-architecture)
7.  [API Specification](#7-api-specification)
8.  [User Interface Requirements](#8-user-interface-requirements)
9.  [Appendix](#9-appendix)

---

## 1. Introduction

### 1.1 Purpose
This document specifies the software requirements for the **RBAC (Role-Based Access Control) Multi-Instance Content Governance System**. The purpose of this system is to provide a secure, auditable, and controlled environment for managing WordPress content across multiple user workspaces, with a strict promotion pipeline enforced by a central administrative authority.

### 1.2 Scope
The system enables:
-   **Isolated Workspaces:** Each content editor receives a private, sandboxed WordPress instance.
-   **Granular Permissions:** Fine-grained control over who can create, review, approve, and deploy content.
-   **Content Governance:** A mandatory promotion workflow (Draft → Review → Approved → Live) prevents unauthorized changes to production.
-   **Full Auditability:** Every action is logged and traceable to a specific user.

### 1.3 Target Audience
-   **Content Editors:** Create and manage content in their isolated workspaces.
-   **Admins:** Review submitted changes ("deltas") and approve them for staging.
-   **Super Admins:** Perform final review and release content to Production.
-   **Developers/DevOps:** Maintain the infrastructure and integrate with CI/CD pipelines.

### 1.4 Glossary
| Term | Definition |
| :--- | :--- |
| **RBAC** | Role-Based Access Control. |
| **Instance** | A unique WordPress environment (database) for a user or shared purpose (e.g., staging, production). |
| **Delta** | A tracked, granular change made within a WordPress instance. |
| **Snapshot** | A collection of approved Deltas ready for promotion. |
| **Promotion** | The act of moving a Snapshot from one environment tier to the next. |
| **SSO** | Single Sign-On. A centralized login mechanism. |
| **JWT** | JSON Web Token. A standard for secure authentication tokens. |

---

## 2. System Overview

### 2.1 High-Level Architecture
The system consists of three primary components interacting as follows:

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                               USER INTERFACE                                    │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │           React Admin Panel (Vite, Port 5173)                           │   │
│   │  - Login / Logout                                                       │   │
│   │  - Dashboard (Role-based views)                                         │   │
│   │  - User/Role/Privilege Management                                       │   │
│   │  - Delta Review & Approval                                              │   │
│   │  - WordPress Workspace Launcher                                         │   │
│   └───────────────────────────────────┬─────────────────────────────────────┘   │
│                                       │                                         │
│                                       │ HTTP (REST API)                         │
│                                       ▼                                         │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │           FastAPI Backend (Python, Port 8000)                           │   │
│   │  - /auth: JWT Authentication, SSO, MFA                                  │   │
│   │  - /users, /roles: RBAC Management                                      │   │
│   │  - /instances: Workspace Provisioning                                   │   │
│   │  - /deltas, /snapshots, /promotions: Content Governance                 │   │
│   │  - /sync: Cross-Instance Content Synchronization                        │   │
│   │  - /security: IP Policies, Rate Limits                                  │   │
│   │  - /audit: Event Logging                                                │   │
│   └─────────────────────┬────────────────────────────┬──────────────────────┘   │
│                         │                            │                          │
│                         │ SQLAlchemy ORM             │ PyMySQL Direct           │
│                         ▼                            ▼                          │
│   ┌────────────────────────────┐   ┌────────────────────────────────────────┐   │
│   │     SQLite (sql_app.db)    │   │           MySQL (Multi-Tenant)         │   │
│   │  - Users, Roles, Privileges│   │  - rbac_db (Main/Seed)                 │   │
│   │  - Instances Metadata      │   │  - rbac_db_superadmin                  │   │
│   │  - Deltas, Snapshots       │   │  - rbac_db_u1, rbac_db_u2, ...         │   │
│   │  - Audit Logs              │   │  (Each contains full WordPress tables) │   │
│   │  - Security Policies       │   │                                        │   │
│   └────────────────────────────┘   └────────────────────────────────────────┘   │
│                                                                                 │
│                                       ▲                                         │
│                                       │ DB Connection per Request               │
│                                       │                                         │
│   ┌─────────────────────────────────────────────────────────────────────────┐   │
│   │               WordPress Docker Container (Port 8081)                    │   │
│   │  - Shared PHP Codebase (/wordpress)                                     │   │
│   │  - RBAC Integration MU-Plugin                                           │   │
│   │  - Dynamic DB Switching based on URL (/user1, /user2, /superadmin)      │   │
│   └─────────────────────────────────────────────────────────────────────────┘   │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Technology Stack
| Component | Technology |
| :--- | :--- |
| Backend API | Python 3.x, FastAPI, Uvicorn |
| ORM/Database | SQLAlchemy (SQLite), PyMySQL (MySQL) |
| Frontend | React 18, Vite, JavaScript |
| CMS | WordPress 6.x (PHP 8.x) |
| Infrastructure | Docker, Docker Compose |
| Authentication | OAuth2, JWT, TOTP (MFA) |
| Version Control (Content) | Git |

---

## 3. Functional Requirements

### 3.1 Authentication (FR-AUTH)
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| FR-AUTH-01 | Users shall authenticate using email and password. | High |
| FR-AUTH-02 | The system shall issue a JWT upon successful login. | High |
| FR-AUTH-03 | Users shall be able to enable/disable TOTP-based MFA on their account. | Medium |
| FR-AUTH-04 | The system shall require MFA code at login if MFA is enabled. | High |
| FR-AUTH-05 | Users shall be able to request a password reset via email. | Medium |
| FR-AUTH-06 | Admins shall be able to invite new users by generating an activation link. | Medium |
| FR-AUTH-07 | Users with status other than `ACTIVE` shall be denied login. | High |

### 3.2 User Management (FR-USER)
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| FR-USER-01 | Admins shall be able to create, update, and disable user accounts. | High |
| FR-USER-02 | User accounts shall have one of the following statuses: `ACTIVE`, `PENDING`, `INVITED`, `LOCKED`, `DISABLED`. | High |
| FR-USER-03 | Admins shall be able to assign one or more Roles to a User. | High |
| FR-USER-04 | Users shall be able to view and update their own profile information. | Medium |

### 3.3 RBAC (FR-RBAC)
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| FR-RBAC-01 | The system shall support a many-to-many relationship between Users and Roles. | High |
| FR-RBAC-02 | The system shall support a many-to-many relationship between Roles and Privileges. | High |
| FR-RBAC-03 | A user's effective permissions shall be the union of all privileges from all their assigned roles. | High |
| FR-RBAC-04 | Roles can be designated as `is_system_role` to prevent accidental modification. | Medium |
| FR-RBAC-05 | Privileges shall be defined as `resource.action` (e.g., `content.promote`, `user.delete`). | High |

### 3.4 Workspace Management (FR-WORK)
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| FR-WORK-01 | The system shall provision an isolated MySQL database for each user upon workspace creation. | High |
| FR-WORK-02 | The new database shall be seeded by cloning a master template database (`rbac_db_superadmin`). | High |
| FR-WORK-03 | Users shall be able to launch their WordPress workspace from the Admin Panel. | High |
| FR-WORK-04 | Users shall be redirected to their workspace via SSO without re-entering credentials. | High |
| FR-WORK-05 | Workspace status shall be trackable (`ACTIVE`, `STOPPED`, `SUSPENDED`, `ARCHIVED`). | Medium |
| FR-WORK-06 | An Admin/Super Admin shall be able to stop or suspend a user's workspace. | Medium |

### 3.5 Delta & Content Governance (FR-DELTA)
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| FR-DELTA-01 | The WordPress plugin shall capture and record every content change as a Delta. | High |
| FR-DELTA-02 | A Delta shall record: `instance_id`, `entity_type`, `entity_id`, `change_type`, `author_user_id`. | High |
| FR-DELTA-03 | Deltas shall have a status of `PENDING`, `APPROVED`, or `REJECTED`. | High |
| FR-DELTA-04 | An Admin shall be able to view pending Deltas from all user workspaces. | High |
| FR-DELTA-05 | An Admin shall be able to approve or reject a Delta. | High |
| FR-DELTA-06 | A Super Admin shall be able to bundle approved Deltas into a Snapshot. | Medium |
| FR-DELTA-07 | A Super Admin shall be able to promote a Snapshot to the Production instance. | High |

### 3.6 Synchronization (FR-SYNC)
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| FR-SYNC-01 | The system shall be able to push content from the Main instance to all user workspaces. | Medium |
| FR-SYNC-02 | The sync operation shall copy designated WordPress tables (`wp_posts`, `wp_postmeta`, etc.). | Medium |
| FR-SYNC-03 | The system shall be able to notify workspaces when Main is updated (`MAIN_AHEAD` status). | Medium |
| FR-SYNC-04 | Workspaces shall track their sync status against Main to identify conflicts. | Low |

---

## 4. Non-Functional Requirements

### 4.1 Performance (NFR-PERF)
| ID | Requirement | Target |
| :--- | :--- | :--- |
| NFR-PERF-01 | API response time for standard operations | < 500ms |
| NFR-PERF-02 | Workspace provisioning time (DB clone) | < 30 seconds |
| NFR-PERF-03 | System shall support concurrent users | >= 50 |

### 4.2 Security (NFR-SEC)
| ID | Requirement |
| :--- | :--- |
| NFR-SEC-01 | All passwords shall be stored as hashed values using a secure algorithm (bcrypt). |
| NFR-SEC-02 | All API endpoints (except `/auth/token`) shall require a valid JWT. |
| NFR-SEC-03 | JWT tokens shall have a configurable expiration time (default: 60 minutes). |
| NFR-SEC-04 | The system shall support IP-based allow/deny lists. |
| NFR-SEC-05 | The system shall support API rate limiting on a per-user or per-scope basis. |
| NFR-SEC-06 | Failed login attempts shall be logged with IP address and timestamp. |
| NFR-SEC-07 | Accounts shall be lockable after `N` failed login attempts (configurable). |

### 4.3 Scalability (NFR-SCAL)
| ID | Requirement |
| :--- | :--- |
| NFR-SCAL-01 | The multi-database architecture shall allow the system to scale to 100+ user workspaces on a single MySQL server. |
| NFR-SCAL-02 | The shared-codebase WordPress approach shall minimize disk storage overhead. |

### 4.4 Maintainability (NFR-MAINT)
| ID | Requirement |
| :--- | :--- |
| NFR-MAINT-01 | The codebase shall follow a modular structure (Services, APIs, Models). |
| NFR-MAINT-02 | All critical services shall have unit and/or integration tests. |

---

## 5. Data Model & ERD

### 5.1 Entity Relationship Diagram (ERD)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 GOVERNANCE DB (SQLite)                          │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│                       ┌────────────────────┐                                    │
│                       │       users        │                                    │
│                       ├────────────────────┤                                    │
│                       │ id (PK)            │                                    │
│                       │ email (UNIQUE)     │                                    │
│                       │ display_name       │                                    │
│                       │ hashed_password    │                                    │
│                       │ mfa_secret         │                                    │
│                       │ status             │                                    │
│                       │ created_at         │                                    │
│                       │ last_login_at      │                                    │
│                       └────────┬───────────┘                                    │
│                                │                                                │
│           ┌────────────────────┼────────────────────┐                           │
│           │                    │                    │                           │
│           ▼                    ▼                    ▼                           │
│ ┌──────────────────┐  ┌───────────────┐   ┌─────────────────────┐               │
│ │    user_roles    │  │   instances   │   │    super_admins     │               │
│ │  (Junction)      │  ├───────────────┤   ├─────────────────────┤               │
│ ├──────────────────┤  │ id (PK)       │   │ user_id (FK)        │               │
│ │ user_id (FK)     │  │ instance_type │   │ mfa_enforced        │               │
│ │ role_id (FK)     │  │ owner_user_id │◄──│ ip_restricted       │               │
│ └────────┬─────────┘  │ base_url      │   │ allowed_ips (JSON)  │               │
│          │            │ wp_database   │   └─────────────────────┘               │
│          │            │ status        │                                         │
│          ▼            └───────────────┘                                         │
│ ┌──────────────────┐                                                            │
│ │      roles       │                                                            │
│ ├──────────────────┤                                                            │
│ │ id (PK)          │                    ┌──────────────────────┐                │
│ │ name             │                    │       deltas         │                │
│ │ description      │                    ├──────────────────────┤                │
│ │ is_system_role   │                    │ id (PK)              │                │
│ └────────┬─────────┘                    │ instance_id          │                │
│          │                              │ entity_type          │                │
│          ▼                              │ entity_id            │                │
│ ┌──────────────────┐                    │ change_type          │                │
│ │ role_privileges  │                    │ diff_content (JSON)  │                │
│ │   (Junction)     │                    │ author_user_id       │                │
│ ├──────────────────┤                    │ status               │                │
│ │ role_id (FK)     │                    │ reviewed_by          │                │
│ │ privilege_code   │                    │ reviewed_at          │                │
│ └────────┬─────────┘                    │ included_in_snapshot │                │
│          │                              └──────────────────────┘                │
│          ▼                                                                      │
│ ┌──────────────────┐   ┌────────────────────┐   ┌─────────────────────────────┐ │
│ │   privileges     │   │ security_policies  │   │        audit_logs           │ │
│ ├──────────────────┤   ├────────────────────┤   ├─────────────────────────────┤ │
│ │ code (PK)        │   │ password_min_len   │   │ id (PK)                     │ │
│ │ resource         │   │ password_regex     │   │ event_type                  │ │
│ │ action           │   │ lockout_threshold  │   │ actor_user_id               │ │
│ │ description      │   │ mfa_required_admin │   │ resource_type               │ │
│ └──────────────────┘   │ session_timeout    │   │ resource_id                 │ │
│                        └────────────────────┘   │ metadata (JSON)             │ │
│                                                 │ timestamp                   │ │
│                                                 └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────────┐
│                             CMS DBs (MySQL - Per Tenant)                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│   Database: rbac_db_u_editor1                                                   │
│   ┌───────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌────────────────┐  │
│   │   wp_posts    │ │  wp_postmeta    │ │    wp_users     │ │  wp_options    │  │
│   └───────────────┘ └─────────────────┘ └─────────────────┘ └────────────────┘  │
│   (Standard WordPress schema, cloned for each user instance)                    │
│                                                                                 │
│   Custom RBAC Tables (Added by Plugin):                                         │
│   ┌───────────────────────────┐   ┌─────────────────────────┐                   │
│   │   wp_rbac_sync_status     │   │    wp_rbac_sync_log     │                   │
│   ├───────────────────────────┤   ├─────────────────────────┤                   │
│   │ post_id                   │   │ post_id                 │                   │
│   │ main_version              │   │ event_type              │                   │
│   │ local_version             │   │ version                 │                   │
│   │ sync_status (ENUM)        │   │ message                 │                   │
│   │ is_modified_locally       │   │ created_at              │                   │
│   └───────────────────────────┘   └─────────────────────────┘                   │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Table Definitions

#### `users`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | VARCHAR(50) | PK | Unique user identifier (e.g., `u-abc123`). |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL | Login email. |
| `hashed_password` | VARCHAR(255) | NOT NULL | Bcrypt hash of password. |
| `mfa_secret` | VARCHAR(255) | NULLABLE | TOTP secret key for MFA. |
| `status` | VARCHAR(20) | DEFAULT 'ACTIVE' | ACTIVE, PENDING, INVITED, LOCKED, DISABLED. |
| `created_at` | DATETIME | DEFAULT NOW | Account creation timestamp. |

#### `roles`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | VARCHAR(50) | PK | Role identifier (e.g., `role-editor`). |
| `name` | VARCHAR(100) | NOT NULL | Human-readable name. |
| `is_system_role` | BOOLEAN | DEFAULT FALSE | Protects role from deletion. |

#### `privileges`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `code` | VARCHAR(100) | PK | Unique action code (e.g., `content.promote`). |
| `resource` | VARCHAR(50) | NOT NULL | The resource being acted upon. |
| `action` | VARCHAR(50) | NOT NULL | The action being permitted. |

#### `instances`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | VARCHAR(50) | PK | Instance ID (e.g., `u-editor1`). |
| `instance_type` | ENUM | NOT NULL | `USER_WORKSPACE`, `MAIN_TEST`, `LIVE`. |
| `wp_database` | VARCHAR(100) | NOT NULL | MySQL database name for this instance. |
| `status` | ENUM | DEFAULT 'ACTIVE' | `ACTIVE`, `STOPPED`, `SUSPENDED`, `ARCHIVED`. |

#### `deltas`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PK, AUTO_INCREMENT | Unique delta ID. |
| `instance_id` | VARCHAR(100) | NOT NULL | Source instance of the change. |
| `entity_type` | ENUM | NOT NULL | `POST`, `PAGE`, `MEDIA`, `FILE`. |
| `entity_id` | VARCHAR(255) | NOT NULL | WordPress post ID or file path. |
| `change_type` | ENUM | NOT NULL | `CREATE`, `UPDATE`, `DELETE`. |
| `diff_content` | JSON | NULLABLE | Structured JSON diff. |
| `author_user_id` | VARCHAR(100) | NOT NULL | Who made the change. |
| `status` | VARCHAR(20) | DEFAULT 'PENDING' | `PENDING`, `APPROVED`, `REJECTED`. |

---

## 6. Security Architecture

### 6.1 Authentication Flow

```
┌─────────┐                                 ┌──────────────────┐
│  User   │────────(1) POST /auth/token────▶│  FastAPI Backend │
└─────────┘      {email, password}          └────────┬─────────┘
     ▲                                               │
     │                           (2) Verify Password │
     │                               Check MFA       │
     │                               Check Status    │
     │                                               │
     │                               (3) Generate JWT│
     │                                               ▼
     │                                    ┌──────────────────┐
     │◀────────(4) Return JWT Token───────│   JWT Payload:   │
     │           + User Info              │  - sub: email    │
                                          │  - user_id       │
                                          │  - privileges[]  │
                                          │  - exp timestamp │
                                          └──────────────────┘
```

### 6.2 Single Sign-On (SSO) to WordPress

```
┌─────────────┐     ┌───────────────┐     ┌─────────────────────┐     ┌────────────┐
│ React Panel │────▶│ "Launch WP"   │────▶│ GET /auth/wp-session│────▶│ Short-Lived│
│             │     │    Button     │     │       -token        │     │ SSO Token  │
└─────────────┘     └───────────────┘     └─────────────────────┘     │ (60 secs)  │
                                                                       └─────┬──────┘
                                                                             │
     ┌───────────────────────────────────────────────────────────────────────┘
     │
     │   (1) Redirect to: /wordpress/wp-admin/?rbac_sso=<TOKEN>
     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              WORDPRESS                                          │
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────────┐  │
│  │                     RBAC Integration Plugin                               │  │
│  │  (2) Intercept rbac_sso param                                             │  │
│  │  (3) POST /auth/wp-sso-validate { token } ─────▶ FastAPI Backend          │  │
│  │  (4) Receive: { valid: true, user: { id, email, privileges } }            │  │
│  │  (5) Map privileges to WP capabilities                                    │  │
│  │  (6) wp_set_current_user($wp_user_id)                                     │  │
│  │  (7) Redirect to wp-admin/                                                │  │
│  └───────────────────────────────────────────────────────────────────────────┘  │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 6.3 Role & Privilege Hierarchy

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                            SUPER ADMIN                                        │
│                                                                               │
│   Privileges:                                                                 │
│   - system.*                        (All system settings)                     │
│   - user.*                          (Create, disable, delete users)          │
│   - role.*                          (Manage roles and privileges)            │
│   - content.promote_to_live         (Deploy snapshots to production)         │
│   - audit.read                      (View all audit logs)                    │
│   - workspace.manage_all            (Stop, suspend any workspace)            │
└───────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     │ inherits from (conceptual)
                                     ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│                                 ADMIN                                         │
│                                                                               │
│   Privileges:                                                                 │
│   - user.view, user.create, user.update                                      │
│   - content.review                  (View pending deltas)                    │
│   - content.approve                 (Approve deltas to staging)              │
│   - content.reject                  (Reject deltas)                          │
│   - audit.read_own_org              (Audit logs for their scope)             │
└───────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     │ inherits from (conceptual)
                                     ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│                                 EDITOR                                        │
│                                                                               │
│   Privileges:                                                                 │
│   - content.create                  (Create posts/pages in their workspace)  │
│   - content.update_own              (Edit own posts)                         │
│   - content.submit_for_review       (Submit deltas for admin review)         │
│   - workspace.launch_own            (Access their own WP instance)           │
└───────────────────────────────────────────────────────────────────────────────┘
```

### 6.4 Tenant Isolation (Database-per-User)
-   Each user instance connects to an isolated MySQL database (`rbac_db_{user_id}`).
-   An SQL injection in one user's context cannot affect another user's database.
-   Database credentials are managed centrally and passed to WordPress via environment variables/config.

---

## 7. API Specification

### 7.1 Authentication (`/auth`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| POST | `/auth/token` | Login with email/password. Returns JWT. | No |
| POST | `/auth/register` | Self-registration (creates PENDING user). | No |
| POST | `/auth/forgot-password` | Request password reset email. | No |
| POST | `/auth/reset-password` | Reset password using token. | No |
| POST | `/auth/activate` | Activate account using invitation token. | No |
| POST | `/auth/mfa/setup` | Generate MFA secret for current user. | Yes |
| POST | `/auth/mfa/verify` | Verify MFA code. | Yes |
| POST | `/auth/mfa/disable` | Disable MFA (requires current code). | Yes |
| GET | `/auth/me` | Get current user info with privileges. | Yes |
| GET | `/auth/wp-session-token` | Get short-lived SSO token for WordPress. | Yes |
| POST | `/auth/wp-sso-validate` | Validate SSO token (called by WP plugin). | No (API Key) |

### 7.2 Users (`/users`)
| Method | Endpoint | Description | Required Privilege |
| :--- | :--- | :--- | :--- |
| GET | `/users` | List all users. | `user.view` |
| POST | `/users` | Create a new user. | `user.create` |
| GET | `/users/{id}` | Get user by ID. | `user.view` |
| PUT | `/users/{id}` | Update user. | `user.update` |
| DELETE | `/users/{id}` | Disable/delete user. | `user.delete` |
| POST | `/users/{id}/roles` | Assign roles to user. | `role.assign` |

### 7.3 Roles (`/roles`)
| Method | Endpoint | Description | Required Privilege |
| :--- | :--- | :--- | :--- |
| GET | `/roles` | List all roles. | `role.view` |
| POST | `/roles` | Create a new role. | `role.create` |
| PUT | `/roles/{id}` | Update a role. | `role.update` |
| DELETE | `/roles/{id}` | Delete a role. | `role.delete` |
| POST | `/roles/{id}/privileges` | Assign privileges to role. | `role.update` |

### 7.4 Instances (`/instances`)
| Method | Endpoint | Description | Required Privilege |
| :--- | :--- | :--- | :--- |
| GET | `/instances` | List all instances. | `instance.view` |
| GET | `/instances/{id}` | Get instance details. | `instance.view` |
| POST | `/instances` | Create/Provision an instance. | `instance.create` |
| PUT | `/instances/{id}/status` | Start/Stop/Suspend instance. | `instance.manage` |

### 7.5 Workspaces (`/workspace`)
| Method | Endpoint | Description | Required Privilege |
| :--- | :--- | :--- | :--- |
| GET | `/workspace/status` | Get current user's workspace status. | (Authenticated) |
| POST | `/workspace/provision` | Provision the current user's workspace. | `workspace.launch_own` |
| POST | `/workspace/stop` | Stop the current user's workspace. | `workspace.launch_own` |
| POST | `/workspace/launch` | Get launch URL (with SSO token). | `workspace.launch_own` |

### 7.6 Deltas (`/deltas`)
| Method | Endpoint | Description | Required Privilege |
| :--- | :--- | :--- | :--- |
| GET | `/deltas` | List deltas (filterable by status, instance). | `content.review` |
| GET | `/deltas/{id}` | Get delta details. | `content.review` |
| POST | `/deltas` | Record a new delta (from WP plugin). | (API Key) |
| PUT | `/deltas/{id}/approve` | Approve a delta. | `content.approve` |
| PUT | `/deltas/{id}/reject` | Reject a delta. | `content.approve` |

### 7.7 Security (`/security`)
| Method | Endpoint | Description | Required Privilege |
| :--- | :--- | :--- | :--- |
| GET | `/security/policies` | Get current security policy. | `security.view` |
| PUT | `/security/policies` | Update security policy. | `security.update` |
| GET | `/security/ip-policies` | List IP allow/deny rules. | `security.view` |
| POST | `/security/ip-policies` | Create IP policy rule. | `security.update` |
| DELETE | `/security/ip-policies/{id}` | Delete IP policy rule. | `security.update` |

---

## 8. User Interface Requirements

### 8.1 Pages and Views

| Page | Description | Visible To |
| :--- | :--- | :--- |
| **Login** | Email/password form. MFA input if required. | All |
| **Dashboard** | Overview statistics: pending deltas, instances, recent activity. | All (role-filtered) |
| **Users** | CRUD for user accounts. Assign roles. Invite new users. | Admin, Super Admin |
| **Roles** | CRUD for roles. Assign privileges to roles. | Super Admin |
| **Instances** | View all CMS instances. Manage status. | Admin, Super Admin |
| **Deltas** | Review pending changes. Approve/Reject. View history. | Admin, Super Admin |
| **Snapshots** | Bundle approved deltas. Initiate promotion. | Super Admin |
| **Workspace** | Launch button for personal WP. Sync status indicator. | Editor |
| **Security** | Manage password policies, IP rules, rate limits. | Super Admin |
| **Audit Logs** | Searchable log of all system events. | Super Admin |
| **Profile** | Self-service for display name, password, MFA setup. | All |

### 8.2 UI/UX Principles
-   **Role-Based Navigation:** The sidebar menu only displays items the user has privileges to access.
-   **Real-Time Feedback:** Use loading spinners and toast notifications for async actions.
-   **Confirmation Modals:** Destructive actions (delete user, reject delta) require explicit confirmation.
-   **Status Indicators:** Use colored badges for statuses (Active=Green, Pending=Yellow, Rejected=Red).

---

## 9. Appendix

### 9.1 Default Privileges
```
content.create
content.update_own
content.delete_own
content.submit_for_review
content.view_all
content.review
content.approve
content.reject
content.promote_to_staging
content.promote_to_live

user.view
user.create
user.update
user.delete

role.view
role.create
role.update
role.delete
role.assign

instance.view
instance.create
instance.manage

workspace.launch_own
workspace.manage_all

security.view
security.update

audit.read
audit.read_all
```

### 9.2 Environment Variables (Backend)
```bash
# Server
SECRET_KEY=<random-long-string>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Database (SQLite for App, MySQL for WordPress)
DATABASE_URL=sqlite:///./sql_app.db
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_PORT=3306

# WordPress Integration
WP_SSO_SECRET=<shared-secret-for-sso>
```

### 9.3 Test Credentials (Development Only)
| Role | Email | Password |
| :--- | :--- | :--- |
| Super Admin | superadmin@test.com | superadmin123 |
| Admin | admin@company.com | admin@123 |
| Editor | editor@test.com | editor123 |

---

**End of Document**
