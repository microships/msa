# Users acceptance cases · MSA 0.4.0 · Format 3

Start each case from a fresh copy of the public [Users files](examples/users/.mship). Supply a synthetic process map and private files in isolation. All hosts under `.invalid` are illustrative. Use fakes for transport and resources.

## Public reader

| Case | Expected observation |
| --- | --- |
| No selector | Read local. Three HTTP entries use the same origin. The store uses memory and mail goes to the console. |
| Explicit local, process stage, manifest production | Use local. Remove the explicit input and use stage. Remove the process selection and use production. Omit the manifest default and use local. |
| Missing environment, `../local`, escaping link or unsupported edition or format | Fail without another selection or a format 1 lookup. |
| Select `prod` or mix `production` entries with `stage` exits | Fail. No aliases or cross-environment fallback. |
| Use a legacy `[exit.userStore]` binding or add a `direction` field in an adapter | Reject redundant direction and nested plug shapes. |
| Adapter key exists only under the other area | Reject even if the two contracts share a spelling. |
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
| Select stage | Read `USER_PAGE_SIZE=50` from the stage file. Ignore local and production. |
| Duplicate name, malformed line or assignment to MSA_ENV | Reject the selected settings. |
| Public setting contains dollars or equals signs | Preserve the literal value. Do not expand it or use it as an adapter input. |
| Run a public report | Omit engine values and command bodies. |
| Existing project with a different source layout | Resolve the assembly independently of the source directories. |

## Design and measurement

| Case | Expected observation |
| --- | --- |
| Users with all public files | Entry has 3 pins and 1 adapter. Exit has 2 pins and 4 adapters. Core has 5 leaves, 3 directed connections and density 0.15. |
| Remove the schematic pair | Omit Core metrics. Label MSA port totals unverified. Preserve both adapter counts and the C, D and F documentation. |
| Rename one root input only in MSN | Reject the mismatched keys even when the two counts still agree. Preserve the previous pack. |
| One Core leaf | Report one component and zero direct pairs. Omit density. |
| Two isolated Core leaves | Report two components, zero pairs and zero density. |
| Repeat a trace or add a reply channel | Density stays unchanged. A new reverse initiation adds another pair. |
| Read `createUser` across C, D and F | Both records commit before mail. A failure after commit leaves the identity pending. |
| An internal area pin has the same name as a public pin | Count only the root pin in its direction. |

## Input resolution

| Case | Expected observation |
| --- | --- |
| Stage with different synthetic database passwords in file and process | Only the authorized store receives the process value. No credential appears in a report. |
| Remove the process value | Use the stage file. A present empty process value masks the file and fails startup. |
| Supply only a production file for stage | Fail. Missing optional files contribute no values. |
| Production | Require public process input `DB_HOST` and private `DB_PASSWORD` and `SMTP_PASSWORD`. Reject a private name supplied for the public host. |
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
| Copy the completed public `.mship/` alone without the optional design | Write the presentation, general cover, report, metrics, three diagrams and index. Both circuit fields are null. |
| `mua meta run` without diagrams or converter | Replace only the computed metrics. No packing directory is needed. |
| Read `schema.json` with a design | Every asset resolves within the package. Verify index version 1, the three environments in order and equal metrics snapshots. |
| Existing authored `info.md` before first pack | Refuse to overwrite. Keep the authored file. |
| Hand-edit `meta.toml` or remove it | Recompute metrics from public declarations and MSN. Keep `mship.toml` byte-identical. |
| Missing, empty or linked C, D or F document | Fail the full pack without altering prior artifacts. The host can still start. |
| Remove a previously valid design pair | Remove only generated design files and stale Core metrics on the next successful pack. |
| Omit either production plug file or the production variables file | Fail the pack even if the local runtime selection works. |
| Users with process overrides and no private inputs | Include every environment. Preserve public references, redact secret parameters and ignore overrides. |
| One matching MSN and SVG pair | Embed the byte-identical SVG and link its PNG and the source. |
| Ambiguous pair, unsupported input link, invalid environment or failed conversion | Fail without replacing the previous report or images. |
| Run twice alongside a custom presentation | Preserve the presentation and unrelated files. Identical inputs and tools produce the same report. |

## Host

1. Build the store and partially acquire the mail adapter. Inject a construction failure. Observe partial mail release followed by store release, each once, and zero admitted requests.
2. Fail the mail cleanup too. Preserve the construction error, report the secondary error separately and still release the store.
3. On a fresh successful attempt, delay readiness of one supplier. Admit traffic only after every required binding is ready. Stop admission before draining and releasing on shutdown.
4. Read a record without sending mail. On create, reject a duplicate before mail. Simulate failed mail after persistence and verify that the identity remains pending.

The repository check covers the public example data. These are acceptance criteria for format 3 readers, hosts and packers. MUA v0.3.0 implements format 2. The historical Go loader tests cover the format 1 example. Runtime conformance requires separate evidence from the host.
