<link rel="stylesheet" href="assets/assembly.css">

# Microship Assembly

<div class="edition">MSA 0.1.0-draft.1 · Proposal · MSP 0.1.2</div>

<div class="figure-controls">
<label><input type="checkbox" id="msa-pause"> Pause traffic</label>
<label class="zoom"><input type="checkbox" id="msa-zoom"> Enlarge diagrams</label>
</div>

## 1. Bind a microship

![An HTTP entry calls two CORE operations through a single interface. Both use storage and only createUser uses mail.](assets/users.svg)

### What crosses the boundary?

| Region | Contract | Users example |
| --- | --- | --- |
| **IN** | An entry provides an interface to a caller. | `http-api` accepts create and read requests. |
| **CORE** | Behavior depends on interfaces owned by the mship. | `createUser` and `readUser` use the identity store. |
| **OUT** | An outro requires an interface from a supplier. | `identity-store` persists users. `confirmation-mail` sends a message. |

### Two synchronous paths

- **Create** · `POST /users` takes an email. CORE validates it, writes the identity and requests confirmation. A successful call returns an ID. A duplicate fails before mail. A mail failure after a write leaves a pending identity.
- **Read** · `GET /users/{id}` takes an ID. CORE reads the identity and returns a record or a missing-user result. It never constructs a new mail request.
- A response travels back on the original exchange. Direction follows the initiator. An mship may have zero outros.

### Scope of this draft

[MSP v0.1.2 `4](https://github.com/microships/msp/blob/v0.1.2/sigil/intro.md) requires published contracts, an architecture, complete bindings before traffic and cleanup on failed startup. The rules below propose a portable way to meet those obligations. **Must** marks a draft requirement. The Users chip is illustrative.

## 2. Resolve a factory

![A factory key selects the confirmation mail port. The value selects SMTP, a relay and the name of a password variable.](assets/factory.svg)

$$
P_e(s,k)=v,\quad v=(c,p),\quad B_e(s,k)=F_{s,k}(c,p)
$$

| Field | Meaning | Example |
| --- | --- | --- |
| `s` | Section of the profile | `outros` |
| `factoryKey` · `fKey` | Logical factory within that section | `confirmation-mail` |
| `factoryValue` · `fValue` | The entire selection passed to that factory | `(cKey, cParams)` |
| `componentKey` · `cKey` | Registered implementation for this factory | `smtp` |
| `componentParams` · `cParams` | Parameter map for the selected component | `relay`, `passwordVar` |
| `vKey` | Variable name used to obtain a value | `SMTP_PASSWORD` |

### The lookup rule

1. Look up the contract by **(section, fKey)**. The same spelling may occur in different sections. Two bindings for the same pair are invalid.
2. Resolve the selection against the chosen environment. Require a nonempty `cKey` registered for this factory. A profile cannot choose arbitrary executable code.
3. The factory validates the component’s parameter names, required fields, types and constraints. It must reject an incompatible implementation or an unknown parameter.
4. Return an adapter implementing the contract. The composition root injects that adapter into the graph. CORE sees its interface.

### Same factory, different component

| Profile | `fKey` | `cKey` | Required inputs |
| --- | --- | --- | --- |
| local | `confirmation-mail` | `console` | none |
| stage | `confirmation-mail` | `smtp` | relay address and a password reference |

## 3. Select a profile

~~~text
.msa/
  config.toml
  environment/{local,stage}.env
  profiles/{local,stage}.toml
  secrets/{local,stage}.env      # optional, untracked
~~~

### Choose exactly one environment

1. Use a nonempty explicit host selection, then `MSA_ENV`, then `config.toml` field `env`, then `local`. First match wins.
2. Require a single identifier matching `[A-Za-z0-9_-]+`. Resolve paths under the project’s `.msa/` directory. Reject an invalid selector or missing selected profile. Never fall back to another profile after selection.
3. Read `config.toml` and `profiles/<env>.toml`. The optional environment and secret files must belong to the same environment. A missing optional file contributes no keys. A malformed file is an error.

~~~toml
version = 1
env = "local"
language = "go"
~~~

`version` identifies the configuration format. This draft targets format 1. The host must reject unsupported formats. `language` is optional tooling metadata. The host supplies the project root. For example, mship-auth accepts `MSA_ROOT`.

### Decode the stage profile

~~~toml
[entries.http-api]
cKey = "stdlib-http"
addr = "${USERS_ADDR}"
timeoutMs = 2000

[outros.identity-store]
cKey = "sqlite"
path = "${USERS_DB}"

[outros.confirmation-mail]
cKey = "${MAILER}"
relay = "${RELAY}"
passwordVar = "SMTP_PASSWORD"
~~~

- The profile uses TOML tables `[entries.<fKey>]` and `[outros.<fKey>]`. CORE receives bindings in code. There is no `[core]` section.
- Write parameters beside `cKey`. Use strings, booleans, finite numbers and arrays of scalars. TOML types survive resolution. A substituted string stays a string.
- MUA also reads legacy `cParams` and `params` subtables. A reader supporting them must reject duplicate parameter names before flattening. Portable writers emit only flat parameters.

## 4. Inject configuration and secrets

![The selected environment, private secrets and process variables merge in order. The factory resolves the named secret after validating the selected component.](assets/injection.svg)

$$
V_e = E_e \oplus S_e \oplus O
$$

- `E` holds environment defaults. `S` holds private values. `O` holds process overrides. The rightmost **present** key wins, including an empty string.
- Use one `KEY=VALUE` per line. Split at the first equals sign. Ignore blank lines and lines starting with `#`. Use unique variable names. Keep substitutions in profile strings.
- `${KEY}` requires a nonempty value. `${KEY:-fallback}` uses a literal fallback for an absent or empty value. Expand once. A malformed placeholder or unresolved required value fails startup.

### Follow one stage binding

~~~text
environment/stage.env    MAILER=smtp
                         RELAY=smtp.example.invalid:587
profiles/stage.toml      passwordVar="SMTP_PASSWORD"
process                  SMTP_PASSWORD supplied at startup
~~~

1. The loader expands `${MAILER}` and `${RELAY}`. It leaves `passwordVar` equal to the literal name `SMTP_PASSWORD`.
2. The SMTP factory accepts that named input as a `vKey` and requires a nonempty value from the selected variable set. The local console component needs no password.
3. Deliver only the required value to that adapter. A missing required secret aborts assembly before the HTTP listener opens.

### Secret boundary

- Keep credentials out of profiles, public defaults, logs, errors, generated documentation and serialized binding reports. Inject them from a private source or the process. Never use a literal secret fallback.
- A secret reference must be declared by the component contract. The `Var` suffix is the mship-auth convention. MUA does no automatic second lookup for it.
- A host must restrict which secret names each factory can request. Pass a scoped resolver or selected values. A shared variable map inside a loader does not enforce that boundary.

## 5. Start or unwind

$$
\mathrm{serving}\ \Rightarrow\
\forall o\in O_{\mathrm{required}},\ \mathrm{ready}(B_e(o))
$$

### Before accepting traffic

1. **Select** the mship release, role, contracts and environment. Freeze the inputs for this attempt.
2. **Validate** the profile against required entries and outros for that role. Reject missing bindings, unknown factories and invalid parameters before opening resources where possible.
3. **Construct** suppliers in dependency order. Register cleanup as soon as each resource is acquired, including partially built components. Pass the selected interfaces into CORE.
4. **Prepare** every entry with its handler. Keep the traffic gate closed until all required bindings and readiness checks succeed.
5. **Serve** through the prepared entries. On shutdown, stop intake, drain active work according to the contract and release resources in reverse dependency order.

### Trace a failed attempt

| Step | Result | Traffic |
| --- | --- | --- |
| Resolve `http-api`, `identity-store` and `confirmation-mail` | Valid | Closed |
| Open the identity store | Register its close action | Closed |
| Build the mail adapter | A partial allocation fails | Closed |
| Unwind | Release partial mail state, then close the store | Closed |
| Report | Identify the failing factory and cause, redact values | Closed |

Continue cleanup if one close action fails. Preserve the initiating error and report cleanup failures separately. A retry starts a new attempt.

### Evidence for an implementation

- Publish the release and MSP edition, interface contracts, transport mappings, expected failures, timing and delivery guarantees. Map entries, CORE behavior and required suppliers to those contracts.
- Demonstrate a successful binding, missing supplier, unsupported component, absent secret, precedence collision and partial startup failure.
- The MUA loader exposes `Binding{Section, FKey, CKey, Params}`. `Params` represents `cParams`. Component validation, secret authorization, readiness and cleanup remain host responsibilities. Passing loader tests alone covers only part of this draft.

<div class="edition">Microships · Assembly · Unpublished draft · 0.1.0-draft.1</div>
