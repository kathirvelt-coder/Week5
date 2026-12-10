# Enterprise Connector Sync Design

## 1. Overview

The Enterprise HR Assistant can integrate with external enterprise platforms such as Google Drive, SharePoint, and Jira.

These connectors allow the assistant to retrieve approved company documents and keep its knowledge base synchronized with external sources.

## 2. Supported Connectors

| Connector | Data Retrieved | Purpose |
|---|---|---|
| Google Drive | PDF, DOCX, XLSX files | HR policies and employee handbooks |
| SharePoint | Documents and spreadsheets | Enterprise knowledge management |
| Jira | Issues, descriptions, comments | IT support and issue tracking |

## 3. Synchronization Workflow

1. Connect to the external platform using secure OAuth credentials or API tokens.
2. Fetch documents and records from approved folders, sites, or projects.
3. Extract text using the existing unified document loader where applicable.
4. Generate a content hash for each document.
5. Compare the hash with the previously indexed version.
6. Skip unchanged documents.
7. Reprocess changed or newly added documents.
8. Update the vector database and document metadata.
9. Record the synchronization timestamp.

## 4. Synchronization Schedule

| Connector | Sync Frequency | Method |
|---|---|---|
| Google Drive | Every 1 hour | Scheduled incremental sync |
| SharePoint | Every 1 hour | Scheduled incremental sync |
| Jira | Every 30 minutes | Scheduled incremental sync |

An administrator can also trigger manual synchronization when required.

## 5. Metadata Management

Each indexed document stores:

- source
- source_type
- file_name
- page_or_section
- created_date
- last_synced_at
- allowed_roles
- content_hash

The `last_synced_at` field records the most recent successful synchronization time.

## 6. Security

- Use OAuth 2.0 or securely stored API credentials.
- Never store credentials directly in source code.
- Retrieve only documents from approved folders, sites, and projects.
- Preserve source-level access permissions.
- Apply employee and HR role filters during retrieval.
- Log synchronization errors without exposing sensitive information.

## 7. Error Handling

If a connector is temporarily unavailable, the synchronization job records the error and retries during the next scheduled run.

Previously indexed documents remain available according to their existing access permissions until a successful synchronization updates them.

## 8. Implementation Status

This document describes the proposed connector integration architecture.

Google Drive, SharePoint, and Jira live integrations are not implemented in this assessment. The current application demonstrates local document ingestion, metadata tracking, content hashing, and role-based retrieval.

## 9. Future Improvements

- Implement OAuth-based connector authentication.
- Add incremental synchronization using provider change tokens.
- Use Celery and Redis for durable background jobs.
- Add monitoring, retry policies, and synchronization dashboards.
- Handle document deletion and permission changes.