---
name: diagram
description: Author focused Mermaid diagrams for a feature — a Flow (flowchart) for the user/decision path, a Sequence diagram when two or more components interact, and an ERD when persisted data is added or changed. Uses real entity and field names, labels edges, and stays scoped to the feature (not the whole system). Returns raw mermaid fenced blocks the caller embeds. Used inside a PRD (Manny) and for inline plan diagrams (Bryl).
---

# Diagram

Make the behavior visible before it is built. Produce only the diagram types that fit the feature.

## Which diagrams
- **Flow** — `flowchart TD`. The user/decision path. Include for any feature with a flow.
- **Sequence** — `sequenceDiagram`. Request/response across components. Include when >= 2 components
  (e.g. UI -> API -> DB) interact.
- **ERD** — `erDiagram`. The data model. Include when the feature adds or changes persisted data.

## Rules
- **Real names** — actual entities/fields/routes from the feature, never `Foo`/`Bar`/`Example`.
- **Label edges** — every arrow says what happens (`-->|submits|`, `User->>API: POST /x`).
- **Scoped** — diagram the feature, not the whole system. A focused 5–12 node diagram beats a sprawl.
- Output raw ```mermaid fenced blocks; the caller embeds them under a heading.

## Examples
~~~mermaid
flowchart TD
    Start --> Form[Settings form]
    Form -->|submit| Validate{Valid?}
    Validate -->|yes| Save[(Save settings)]
    Validate -->|no| Error[Show field errors]
    Save --> Toast[Success toast]
~~~

~~~mermaid
sequenceDiagram
    User->>SettingsPage: edit + submit
    SettingsPage->>API: PATCH /api/settings
    API->>DB: update user_settings
    DB-->>API: ok
    API-->>SettingsPage: 200 + new values
~~~

~~~mermaid
erDiagram
    USER ||--o| USER_SETTINGS : has
    USER_SETTINGS {
        uuid user_id PK
        boolean email_notifications
        boolean push_notifications
        string theme
    }
~~~
