# Acceptance cases for the Users example

Use the [local](examples/users/.msa/profiles/local.toml) and [stage](examples/users/.msa/profiles/stage.toml) profiles with an empty process map except for the specified inputs. The supplier addresses are illustrative. Run the test in the [README](README.md) for the loader and sample mail policy.

## Exercised against the MUA loader

| Case | Inputs | Expected result |
| --- | --- | --- |
| Local | No override | HTTP at `127.0.0.1:8080` with integer timeout 2000, SQLite at `users.db`, console mail. Looking up the store as an entry fails. |
| Stage | `MSA_ENV=stage` | The resolved SMTP binding carries the literal `SMTP_PASSWORD` name. The sample factory rejects a missing value and accepts a synthetic value. The binding contains no password. |
| Explicit selection | Stage process, explicit `local` | The local profile wins. |
| Isolation | `../local` or missing profile | Invalid selector or missing file. No fallback. |
| Required input | Empty `USERS_DB` in process | Interpolation fails even though the environment file declares a path. |
| Unsupported component | Unknown `MAILER` | The host rejects the unknown selection after loading. |
| Precedence | Same relay key at all three layers | Process wins over private values, private values win over public defaults. An empty process password masks a private password. Local cannot see stage inputs. |

## Additional host acceptance criteria

- **Missing required contract** — Remove `identity-store`. The composition root must refuse to prepare the entries.
- **Unauthorized lookup** — Change `passwordVar` to an unrelated variable. Reject it before reading a secret.
- **Partial startup** — Fail mail construction after opening the store. Verify that partial mail state and then the store are released exactly once. The listener must receive zero requests.
- **Shutdown** — Stop admissions, finish or cancel active requests as specified by the contract, then release resources. A failed release must leave the remaining cleanup actions runnable.

These last cases require an application or test harness with actual resource ownership. MUA’s generic configuration reader cannot establish those properties.
