# Users acceptance cases · MSA 0.3.0

Start each case from a fresh copy of the public [Users files](examples/users/.mship). Supply a synthetic process map and private files in isolation. All hosts under `.invalid` are illustrative. Use fakes for transport and resources.

## Public reader

| Case | Expected observation |
| --- | --- |
| No selector | Read local. Three HTTP entries use the same origin. The store uses memory and mail goes to the console. |
| Explicit local, process stage, manifest prod | Use local. Remove the explicit input and use stage. Remove the process selection and use prod. Omit the manifest default and use local. |
| Missing environment, `../local`, escaping link or unsupported edition or format | Fail without another selection or a format 1 lookup. |
| Same name in both directions | Rename exit `userStore` and its plug to `readUser`. Both direction-qualified lookups still work. |
| Duplicate port, missing exit plug, unknown entry, unknown adapter or wrong direction | Reject before construction. |
| Select `smtp` on `userStore` | Reject the contract mismatch even though both are exits. |
| Remove all exits and exit adapters from a service with no suppliers | Empty exit inventory and no exit plugs are valid. |
| Stage without private inputs | Show `mysql`, integer 3306 and the reference `$DB_PASSWORD`. Preserve the token on a public round trip. |
| Stage with a quoted port, an extra parameter, a missing username or a literal password | Reject without echoing values. |

## Manifest and public settings

| Case | Expected observation |
| --- | --- |
| Missing commands or empty run | The assembly remains valid. No task runs. |
| Integer task, invalid name or nested task table | Reject the manifest without printing scripts. |
| Select stage | Read `USER_PAGE_SIZE=50` from the stage file. Ignore local and prod. |
| Duplicate name, malformed line or assignment to MSA_ENV | Reject the selected settings. |
| Public setting contains dollars or equals signs | Preserve the literal value. Do not expand it or use it as an adapter input. |
| Run a public report | Omit engine values and command bodies. |
| Existing project with a different source layout | Resolve the assembly independently of the source directories. |

## Input resolution

| Case | Expected observation |
| --- | --- |
| Stage with different synthetic database passwords in file and process | Only the authorized store receives the process value. No credential appears in a report. |
| Remove the process value | Use the stage file. A present empty process value masks the file and fails startup. |
| Supply only a prod file for stage | Fail. Missing optional files contribute no values. |
| Prod | Require public process input `DB_HOST` and private `DB_PASSWORD` and `SMTP_PASSWORD`. Reject a private name supplied for the public host. |
| Store requests the mail password | Reject before consulting its source. |
| Duplicate private key, malformed name or malformed reference | Fail without disclosing source values. |
| Escaped dollar or reference whose value starts with a dollar | Remove one leading dollar from `$$price`. Never recursively expand a resolved value. |

## Client

Prepare requests against the local origin with a recording transport, without loading any exit credentials.

| Input | Expected observation |
| --- | --- |
| `readUser` with ID `A B` | GET `http://127.0.0.1:8080/users/A%20B` |
| `createUser` with email `a@example.invalid` | POST `/users` with JSON object `{"email":"a@example.invalid"}`. Preserve a 409 response. |
| `login` with explicit browser request | Hand off `http://127.0.0.1:8080/login` once. Without that request use the ordinary client. |
| Browser request for `readUser`, invocation of `userStore`, extra argument, missing ID or an unsupported transport | Reject without sending or opening anything. |
| Another GET at `/users/{other}` on the same origin | Reject ambiguous routes. |

## Packing

| Input | Expected observation |
| --- | --- |
| New project or existing project without a design | Generate a public report without image links. Initialization leaves room for a design in `.mship/msn/`. |
| Users with process overrides and no private inputs | Include every environment. Preserve public references, redact secret parameters and ignore overrides. |
| One matching MSN and SVG pair | Embed the byte-identical SVG and link its PNG and the source. |
| Ambiguous pair, unsupported input link, invalid environment or failed conversion | Fail without replacing the previous report or images. |
| Run twice alongside a custom presentation | Preserve the presentation and unrelated files. Identical inputs and tools produce the same report. |

## Host

1. Build the store and partially acquire the mail adapter. Inject a construction failure. Observe partial mail release followed by store release, each once, and zero admitted requests.
2. Fail the mail cleanup too. Preserve the construction error, report the secondary error separately and still release the store.
3. On a fresh successful attempt, delay readiness of one supplier. Admit traffic only after every required binding is ready. Stop admission before draining and releasing on shutdown.
4. Read a record without sending mail. On create, reject a duplicate before mail. Simulate failed mail after persistence and verify that the identity remains pending.

The repository check covers the published example data. MUA v0.3.0 tests public format 2 inspection, HTTP clients and packing. The historical Go loader tests cover the format 1 example. Runtime conformance requires separate evidence from the host.
