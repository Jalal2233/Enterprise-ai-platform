# Security, Error Handling, and Observability Design

## Status

This document defines the planned security and reliability rules. Each rule must be implemented and tested during its development phase before it is treated as complete.

## Authentication

- Passwords are hashed with Argon2 or bcrypt and are never stored as plain text.
- Login creates a short-lived access token and a longer-lived refresh token.
- Tokens are delivered through secure `httpOnly` cookies.
- Production cookies use `Secure` and an appropriate `SameSite` setting.
- Refresh tokens are stored in the database only as hashes.
- Refresh-token rotation is used when a new access token is issued.
- Logout revokes the refresh token.
- Reuse of an old refresh token is treated as a security event.
- Login, registration, password-reset, upload, and AI endpoints are rate limited.
- Email verification and password reset use expiring, single-use tokens.

## Authorization and Workspace Isolation

- Authentication answers: "Who is this user?"
- Authorization answers: "What is this user allowed to do?"
- Workspace roles are owner, admin, member, and viewer.
- The backend checks authentication, workspace membership, and role on every protected request.
- Hiding a frontend button is not security.
- Every workspace-owned database query filters by `workspace_id`.
- Vector searches also filter by authorized workspace metadata.
- Knowing a document, conversation, report, or agent-run ID never grants access by itself.

## API Keys and Secrets

- API keys, database passwords, JWT secrets, and webhook secrets must never be committed to GitHub.
- Real secrets live only in a local `.env` file or the deployment platform's secret store.
- `.env` is excluded through `.gitignore`.
- `.env.example` may contain variable names and safe placeholder values only.
- Secrets must never be hardcoded in frontend or backend code.
- Frontend environment variables are public and must contain non-secret values only.
- Secrets must never appear in screenshots, logs, error responses, or audit metadata.
- Before every commit, staged filenames are checked with `git status` and `git diff --cached --name-only`.
- If a secret is exposed, it is rotated immediately. Deleting the file later is not enough because Git history may still contain it.

## Error Handling

The backend uses one central error-handling system.

Every API error returns a consistent structure:

```json
{
  "success": false,
  "error": {
    "code": "DOCUMENT_NOT_FOUND",
    "message": "The requested document was not found.",
    "request_id": "unique-request-id"
  }
}