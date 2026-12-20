# F · Users flows

Each path starts at a pin in [C](component-diagram.md). Read and write annotations refer to [D](data-diagram.md).

## readUser

```mermaid
sequenceDiagram
    participant A as readUser
    participant B as lookup
    participant C as store
    participant D as userStore
    A->>B: Lookup by id
    B->>C: read(id)
    C->>D: Read USER
    D-->>C: Record, missing or failure
    C-->>B: Result
    B-->>A: 200, 404 or 503
```

No writes. A missing user returns 404. Supplier failure returns 503.

## createUser

```mermaid
sequenceDiagram
    participant A as createUser
    participant B as register
    participant C as store
    participant D as userStore
    participant E as mail
    participant F as mailer
    A->>B: Register email
    alt Invalid email
        B-->>A: 400
    else Valid email
        B->>C: create(email)
        C->>D: Insert USER and pending IDENTITY atomically
        D-->>C: Outcome
        C-->>B: Outcome
        alt Duplicate or storage failure
            B-->>A: 409 or 503
        else Committed
            B->>E: send(email)
            E->>F: Request confirmation
            F-->>E: Outcome
            E-->>B: Outcome
            B-->>A: 201 with id or 503 on mail failure
        end
    end
```

A duplicate returns 409. Storage failure returns 503. Neither sends mail. A mail failure happens after commit and leaves the identity pending.

## login

```mermaid
sequenceDiagram
    participant A as login
    participant B as signIn
    A->>B: Request sign-in page
    B-->>A: 200 with page or 503
```

No exit, read or write. Further browser interaction is outside this flow.
