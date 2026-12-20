# C · Users components

The boundary has three entries and two exits. Each entry uses the same HTTP server. Core owns the operations and the interfaces it needs. Assembly selects implementations for each exit.

```mermaid
flowchart LR
  subgraph ENTRY
    readUser[readUser]
    createUser[createUser]
    login[login]
  end
  subgraph CORE
    lookup[lookup]
    register[register]
    signIn[signIn]
    store((store))
    mail((mail))
    lookup -->|read| store
    register -->|create| store
    register -->|send| mail
  end
  subgraph EXIT
    userStore[userStore]
    mailer[mailer]
  end
  readUser --> lookup
  createUser --> register
  login --> signIn
  store --> userStore
  mail --> mailer
```

- `store` requires `UserStore`. `mail` requires `Mailer`. The arrows show initiations. A return travels over the original interaction.
- `signIn` serves the page locally. Loading the page establishes no session.
- The [data model](data-diagram.md) defines the records behind `userStore`. The [flows](flow-diagram.md) explain when each connection is used.
