# Database Schema Design

## Status

This is the planned relational schema. Tables will be created through SQLAlchemy models and migrations during backend development.

SQLite will be used during early local development. The schema must remain compatible with PostgreSQL for the production-oriented setup.

## Design Rules

- Every table uses a UUID primary key.
- Every workspace-owned record contains `workspace_id`.
- Backend queries must always filter by the authorized workspace.
- Passwords are stored only as secure hashes.
- Refresh tokens are stored only as hashes.
- Original documents remain in private file storage, not inside the relational database.
- Embeddings remain in ChromaDB; relational tables store document and chunk metadata.
- Important records include `created_at` and `updated_at` timestamps.
- User-facing deletion should be controlled and audited.

## Tables

### users

Stores registered user accounts.

- `id`
- `full_name`
- `email` — unique and indexed
- `password_hash`
- `is_active`
- `is_superuser`
- `created_at`
- `updated_at`

### refresh_tokens

Stores revocable login sessions without storing the raw token.

- `id`
- `user_id` — foreign key to `users`
- `token_hash` — unique and indexed
- `expires_at`
- `revoked_at`
- `created_at`

### workspaces

Represents a company or team boundary. Documents, chats, reports, and agent runs belong to a workspace.

- `id`
- `name`
- `slug` — unique
- `owner_id` — foreign key to `users`
- `created_at`
- `updated_at`

### workspace_members

Connects users to workspaces and defines their role.

- `id`
- `workspace_id` — foreign key to `workspaces`
- `user_id` — foreign key to `users`
- `role` — owner, admin, member, or viewer
- `created_at`
- `updated_at`

Constraint: the same user cannot be added twice to the same workspace.

### documents

Stores uploaded document metadata and processing status.

- `id`
- `workspace_id` — foreign key to `workspaces`
- `uploaded_by_id` — foreign key to `users`
- `original_filename`
- `stored_filename`
- `file_type`
- `mime_type`
- `file_size_bytes`
- `storage_path`
- `status` — uploaded, processing, ready, or failed
- `error_message`
- `page_count`
- `chunk_count`
- `created_at`
- `updated_at`

Indexes: `workspace_id`, `uploaded_by_id`, and `status`.

### document_chunks

Stores metadata for text chunks. The embedding vector itself is stored in ChromaDB.

- `id`
- `document_id` — foreign key to `documents`
- `workspace_id` — foreign key to `workspaces`
- `chunk_index`
- `page_number`
- `character_count`
- `vector_id` — matching identifier in ChromaDB
- `created_at`

Constraint: one document cannot contain duplicate chunk indexes.

### conversations

Stores AI chat conversations inside a workspace.

- `id`
- `workspace_id` — foreign key to `workspaces`
- `user_id` — foreign key to `users`
- `title`
- `created_at`
- `updated_at`

### messages

Stores user and assistant messages.

- `id`
- `conversation_id` — foreign key to `conversations`
- `role` — user, assistant, or system
- `content`
- `model_name`
- `created_at`

### message_sources

Stores citations used by an assistant answer.

- `id`
- `message_id` — foreign key to `messages`
- `document_id` — foreign key to `documents`
- `chunk_id` — foreign key to `document_chunks`
- `page_number`
- `relevance_score`
- `created_at`

### analytics_reports

Stores generated data-analysis results.

- `id`
- `workspace_id` — foreign key to `workspaces`
- `created_by_id` — foreign key to `users`
- `source_document_id` — optional foreign key to `documents`
- `title`
- `summary`
- `result_json`
- `created_at`
- `updated_at`

### agent_runs

Stores one complete LangGraph agent task.

- `id`
- `workspace_id` — foreign key to `workspaces`
- `user_id` — foreign key to `users`
- `task_type`
- `status` — pending, running, waiting_for_approval, completed, or failed
- `input_text`
- `output_text`
- `error_message`
- `started_at`
- `completed_at`
- `created_at`

### agent_steps

Stores the trace of each agent decision or tool call.

- `id`
- `agent_run_id` — foreign key to `agent_runs`
- `step_index`
- `step_type`
- `tool_name`
- `input_json`
- `output_json`
- `status`
- `created_at`

### automation_runs

Records n8n or internal automation executions.

- `id`
- `workspace_id` — foreign key to `workspaces`
- `workflow_name`
- `trigger_type`
- `status` — pending, running, completed, or failed
- `input_json`
- `output_json`
- `error_message`
- `started_at`
- `completed_at`
- `created_at`

### audit_logs

Records sensitive actions for accountability.

- `id`
- `workspace_id` — optional foreign key to `workspaces`
- `user_id` — optional foreign key to `users`
- `action`
- `resource_type`
- `resource_id`
- `metadata_json`
- `ip_address`
- `created_at`

Audit logs must never contain passwords, raw tokens, or private document content.

## Main Relationships

- One user can own many workspaces.
- One workspace can have many members.
- One user can belong to many workspaces.
- One workspace can contain many documents, conversations, reports, agent runs, and automation runs.
- One document can contain many chunks.
- One conversation can contain many messages.
- One assistant message can cite many document chunks.
- One agent run can contain many agent steps.

## Data Isolation Rule

Knowing a document, conversation, report, or agent-run ID is never enough to access it. The backend must verify that the current user belongs to the record's workspace and has the required role before returning or modifying data.
