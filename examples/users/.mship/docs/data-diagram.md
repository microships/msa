# D · Users data

`userStore` owns the logical records below. Local memory simulates the same model as the persistent SQL adapter. The mail supplier owns delivery outside Users.

```mermaid
erDiagram
    USER ||--|| IDENTITY : owns
    USER {
        string id PK
        string email UK
    }
    IDENTITY {
        string userId PK,FK
        string status
    }
```

- `USER.id` identifies one user. `email` is unique. `IDENTITY.userId` references that same user.
- `UserStore.create` inserts both records atomically with status `pending`. A duplicate email creates neither. Confirmation is outside the illustrated operations.
- `UserStore.read` returns the public `id` and `email` fields. A missing user returns no record.
- A failed `Mailer.send` leaves the committed records intact. See [createUser](flow-diagram.md#createuser).
