<link rel="stylesheet" href="assets/assembly.css">

# Microship Assembly

<div class="edition">MSA 0.3.0 · Released · MSP 0.1.2 · Format 2</div>

## 1. Read the boundary

A caller wants to read a user. It needs an entry, an address and an ID. The service needs a store that can read records. Both sides can discover their connection points without seeing how CORE implements the lookup.

<div class="figure-controls">
<fieldset><legend>Users · environment</legend>
<label><input type="radio" name="msa-env" id="msa-local" checked> local</label>
<label><input type="radio" name="msa-env" id="msa-stage"> stage</label>
<label><input type="radio" name="msa-env" id="msa-prod"> prod</label>
</fieldset>
<label><input type="checkbox" id="msa-pause"> Pause traffic</label>
<label class="zoom"><input type="checkbox" id="msa-zoom"> Enlarge diagrams</label>
</div>

![Three entries reach an encapsulated core. The store and mail adapters change with the environment.](assets/users.svg)

| Environment | Entry origin | userStore | mailer |
| --- | --- | --- | --- |
| local | `http://127.0.0.1:8080` | memory | console |
| stage | `https://stage.example.invalid` | mysql | console |
| prod | `https://users.example.invalid` | mysql | smtp |

### Follow the initiator

- **IN** exposes entries. A caller starts a flow through `readUser`. The record comes back on the same exchange.
- **CORE** owns the behavior. The public inventory reveals neither its internal components nor its control flow.
- **OUT** exposes exits. Users initiates a separate interaction through `userStore`. An exit is the required interface called an **outro** in MSP. A reply to a caller never creates an exit.

### Scope and authority

[MSP 0.1.2, section 4](https://github.com/microships/msp/blob/v0.1.2/sigil/intro.md) defines beta conformance. MSA specifies a portable boundary inventory, adapter selection and startup procedure. **Must** marks a requirement of this MSA edition. Users is an example. Its names, endpoints and implementation choices are illustrative.

## 2. Select an assembly

The host supplies a project root. A reader starts at `.mship/mship.toml`. The manifest and configuration tables use UTF-8 TOML. Public engine settings and private inputs use separate UTF-8 line files. The optional design directory is independent of startup.

~~~text
.mship/
├── mship.toml
├── env/
│   ├── local.env
│   ├── stage.env
│   └── prod.env
├── msn/
│   ├── <design>.msn
│   └── <design>.svg
├── configs/
│   ├── ports/
│   │   ├── entries.toml
│   │   └── exits.toml
│   ├── adapters.toml
│   └── plugs/
│       ├── local.toml
│       ├── stage.toml
│       └── prod.toml
└── secrets/
    └── <env>.env
~~~

### Identify the release

~~~toml
name = "users"
version = "1.0.0"
msa = "0.3.0"
format = 2
env = "local"

[commands]
run = ""
~~~

`name` identifies the mship. `version` identifies its release. `msa` names the required protocol edition and `format` the integer configuration format. These four fields are required. A reader must reject unsupported editions and formats. The optional `env` selects a project default.

### Keep commands in one manifest

The optional `[commands]` table holds public project tasks. Keys follow the identifier grammar below. Each value must be a string without NUL. An omitted or empty `run` leaves execution unconfigured. For example, a Go project could set `run = "go run ./bin"`. A command runner defines how to invoke a task and append arguments. Only an explicit request to run a trusted command permits execution.

A reader must validate this table without evaluating it. Declaring a command grants no permission to resolve inputs. An executed command can use the invoking user’s privileges and inherited process environment. Keep credentials out of scripts. Omit command bodies from assembly reports. A host can discard this table after validation.

### Select exactly one environment

1. Take the first nonempty selection in this order — explicit host input, process `MSA_ENV`, manifest `env`, then `local`.
2. Require a full match for `[A-Za-z0-9_-]+`. Resolve all files inside the supplied `.mship/` tree. Reject invalid paths, escaping links and a missing selected plug file. Never retry with another environment.
3. Read both port inventories, the adapter catalog and `configs/plugs/<env>.toml`. Use only the matching `env/<env>.env` for public engine defaults and `secrets/<env>.env` for private inputs. A process override cannot switch the selected files mid-attempt.

### Configure the engine

An initializer must create a public settings file for its initial environment, even if it contains only comments. For readers the selected public file is optional. Its settings belong to the mship. Commit one file per configured environment. Users sets `USER_PAGE_SIZE=10` locally, `50` in stage and `100` in prod. A reservation engine could use two independent durations.

~~~dotenv
STC_PROPOSAL=24h
STC_CONFIRMED=24h
~~~

Read UTF-8 lines of `NAME=value`. Ignore blank lines and lines beginning with `#`. Split at the first equals sign and preserve the value literally. Names must match `[A-Za-z_][A-Za-z0-9_]*`. Reject duplicates, malformed lines, NUL and the reserved selector `MSA_ENV`. Never source this file in a shell, expand variables or export its contents to the process.

The host defines allowed engine names, types, defaults and constraints. For those names a present process value overrides the file, even when empty. Validate the result before starting CORE. Missing required settings and invalid values must fail startup. A missing file contributes no settings. Keep this namespace separate from private inputs and adapter parameters. A public file cannot resolve a plug reference or grant permission to read a process variable.

### Suggested source layout

The following scaffold illustrates ownership. Languages may use other paths. Readers locate the assembly through `.mship/` alone.

~~~text
project/
├── .mship/       public assembly, design and private input boundary
├── bin/          executable entry points and composition
└── lib/
    ├── entry/    HTTP, gRPC and worker adapters
    ├── core/     use cases, domain rules and port interfaces
    └── exit/     database, queue and external service adapters
~~~

At startup, `bin/` selects the environment, validates engine settings, constructs exit adapters and injects them into CORE. It connects entry handlers to use cases and starts listeners last. During a request the packet travels from ENTRY through CORE to any required EXIT. The source dependencies point inward. Both adapter layers depend on contracts owned by CORE. CORE can run against test doubles without importing either layer. An executable in `bin/` can serve several entry ports.

### Parsing rules

Names, port keys, adapter keys, contracts, operations and parameter names are case-sensitive identifiers matching `[A-Za-z][A-Za-z0-9_-]*`. Release and edition strings must be nonempty. Reject duplicate definitions, unknown fields, missing required fields and wrong types. File order has no meaning. A reader must preserve references when writing public data.

## 3. Declare ports

A port describes the interface at the boundary. Its identity is the pair **(direction, pKey)**. A name may occur once in each direction. The filename gives the direction. Each top-level table names one port.

### IN · configs/ports/entries.toml

~~~toml
[readUser]
contract = "ReadUser"
transport = "http"
method = "GET"
path = "/users/{id}"

[createUser]
contract = "CreateUser"
transport = "http"
method = "POST"
path = "/users"
body = ["email"]

[login]
contract = "Login"
transport = "http"
method = "GET"
path = "/login"
open = true
~~~

One entry key selects one callable operation. A service with several operations can expose each through its own entry and share a listener. Every entry declares a `contract` and a `transport`. Section 7 defines the HTTP fields. Other transports require their own mapping before a client can invoke them.

### OUT · configs/ports/exits.toml

~~~toml
[userStore]
contract = "UserStore"
operations = ["read", "create"]

[mailer]
contract = "Mailer"
operations = ["send"]
~~~

Each exit declares a `contract` and a nonempty array of distinct required `operations`. One adapter must supply them all. An empty exit inventory is valid. A port may include an optional string `description` in either inventory. CORE has no inventory file.

### Contract identity

Each `contract` names a published interface in the selected mship release. Its definition governs inputs, outputs, failures, timing and delivery. The inventory lets tools find the contract. A matching name alone cannot establish behavioral compatibility.

## 4. Register adapters

The catalog in `configs/adapters.toml` lists implementations available to this mship. Each table key is an **aKey**. An implementation can serve several ports. The host registers the executable code for each selected key.

~~~toml
[httpServer]
direction = "entry"
implements = ["ReadUser", "CreateUser", "Login"]
transport = "http"
params = { origin = "string" }

[memory]
direction = "exit"
implements = ["UserStore"]

[mysql]
direction = "exit"
implements = ["UserStore"]
[mysql.params]
host = "string"
port = "integer"
database = "string"
username = "string"
password = "secret"

[console]
direction = "exit"
implements = ["Mailer"]

[smtp]
direction = "exit"
implements = ["Mailer"]
params = { relay = "string", password = "secret" }
~~~

### Check compatibility

1. Require `direction` to match the target port, either `entry` or `exit`. The nonempty, duplicate-free `implements` list must name contracts from that direction. It must include the target contract.
2. Entry adapters must declare a `transport` matching the entry. Exit adapters omit this field. The host must verify that the registered implementation satisfies the declared contract and transport.
3. The optional `params` table lists every required input. Omission means no inputs. Reject missing or extra parameters. The name `adapter` is reserved for selection. Factories must enforce implementation constraints such as an allowed port range.

### Parameter types

| Declaration | Accepted value |
| --- | --- |
| `string` | A TOML string or a reference resolved to a string |
| `integer`, `float`, `boolean` | A literal of that TOML type. Floats must be finite. |
| `secret` | A named reference to an authorized private input |

A catalog entry can describe a mock, sandbox or production adapter. Reading a catalog must never execute code or load a module from a supplied path.

## 5. Plug adapters into ports

A plug selects one adapter and supplies its parameters. The selected environment determines the mapping. The port keeps its identity when the adapter changes.

$$
P_e(d,\mathrm{pKey})=\mathrm{pValue}=(\mathrm{aKey},\mathrm{aValue})
$$

![The stage plug for exit.userStore selects mysql and five parameters.](assets/factory.svg)

### configs/plugs/stage.toml

~~~toml
[entry.readUser]
adapter = "httpServer"
origin = "https://stage.example.invalid"

[entry.createUser]
adapter = "httpServer"
origin = "https://stage.example.invalid"

[entry.login]
adapter = "httpServer"
origin = "https://stage.example.invalid"

[exit.userStore]
adapter = "mysql"
host = "db.stage.example.invalid"
port = 3306
database = "users"
username = "users_app"
password = "$DB_PASSWORD"

[exit.mailer]
adapter = "console"
~~~

### Decode a selection

- Require exactly one table per declared port. Reject missing, duplicate and undeclared bindings. Only `entry` and `exit` groups are valid.
- The table `[exit.userStore]` gives `d = exit` and `pKey = userStore`. Its literal `adapter` field gives `aKey = mysql`. Every remaining field belongs to the flat parameter map `aValue`.
- A factory asks for a port by direction and key. The host validates the selection against the catalog and resolves inputs for that port. The factory receives the selected `pValue`. CORE receives the constructed interface.

## 6. Resolve inputs privately

An inspector can show that MySQL needs `$DB_PASSWORD`. Only the authorized runtime needs its value. An edit or inspection must preserve the original token.

![A parameter reference goes through a policy check before the host resolves it and gives one value to the adapter.](assets/injection.svg)

### Read the parameter

| Public TOML | Interpretation |
| --- | --- |
| `database = "users"` | Literal string |
| `port = 3306` | Literal integer |
| `host = "$DB_HOST"` | Public input supplied by the process |
| `password = "$DB_PASSWORD"` | Private input selected by name |
| `label = "$$price"` | Literal `$price`, when the adapter declares `label` |

Only a parameter string beginning with `$` has special syntax. A single leading dollar requires a complete variable name matching `[A-Za-z_][A-Za-z0-9_]*`. Two leading dollars escape one. Reject malformed references, embedded expressions after a leading dollar and fallbacks. Expand once. Never evaluate shell syntax, substitute into keys or coerce a string to another type.

### Authorize before lookup

Independently of the project files, the host must authorize each reference for the selected release, direction, port, adapter and parameter before consulting its source. A public declaration cannot grant access to arbitrary process variables. In Users, only `exit.userStore` on `mysql` may request `DB_PASSWORD` for `password`. A public parameter must never read a private name.

### Resolve once per attempt

- A `string` reference reads an authorized public process variable. A `secret` requires a reference. For private names, a present process value wins over the selected private file, even when empty. A missing or empty resolved input aborts assembly.
- In `secrets/<env>.env` use UTF-8 lines of `NAME=value`. Split on the first equals sign. Preserve the rest literally. Ignore blank lines and lines beginning with `#`. Reject invalid names, duplicate keys and malformed lines. An absent file supplies no values.
- Pass only the authorized inputs to their adapter. Keep private files out of source control. Never include secret values in errors, logs, reports, generated files or public configuration. A deployment can supply its process values from an external provider.

## 7. Call an entry

A client needs the entry declaration and its selected public connection details. It can prepare a request without constructing the mship, resolving exits or reading private files. Only an explicit caller action can send a request or open a browser.

### Resolve a destination

For `transport = "http"` the entry adapter must declare `origin` as a string. It supplies an absolute HTTP or HTTPS origin with a host and optional port, without credentials, path, query or fragment. It is the caller's destination. The host controls where to listen.

The entry must declare `method` and `path`. This edition maps `GET` and `POST`. A path starts with a single slash. Use nonempty literal segments of ASCII letters, digits, underscores and hyphens or a whole segment like `{id}`. The root `/` is valid. Reject duplicate method and path patterns at the same origin, including patterns that differ only in variable names. Among matching routes a literal takes precedence over a variable at the first differing segment. Reject a call if the resulting path would select another entry.

### Map arguments

1. Select an entry by `pKey`. Reject unknown targets, exits and unsupported mappings. Use only that entry's resolved origin. A caller argument cannot change the destination. Confirm the selected origin before using an untrusted project.
2. Each path placeholder names one required string input. Optional `query` and `body` lists name additional required string inputs. Names must be distinct identifiers across all three locations. Reject unknown, missing, duplicate or empty arguments.
3. Encode path and query values as UTF-8, percent-encoding all bytes outside the URI unreserved set. Reject dot and double-dot path arguments. Emit query pairs in declared order. A declared body requires `POST` and a nonempty list. Send one JSON object with those fields as `application/json`.
4. The optional boolean `open` defaults to false. Only a bodyless `GET` can opt in. Browser invocation requires both this flag and an explicit caller request. Never place a private assembly input in a URL.

### Users · local

| Entry and arguments | Request at `http://127.0.0.1:8080` |
| --- | --- |
| `readUser` with `id = "A B"` | `GET /users/A%20B` |
| `createUser` with `email = "a@example.invalid"` | `POST /users` with `{"email":"a@example.invalid"}` |
| `login` with browser requested | Open `http://127.0.0.1:8080/login` |

The client preserves the response status and body. It must not forward a call to another origin automatically. Browser handoff leaves the session with the browser. Opening a page provides no evidence that authentication succeeded.

## 8. Start or unwind

$$
\mathrm{serving}\ \Rightarrow\
\forall o\in O_{\mathrm{required}},\ \mathrm{ready}(B_e(o))
$$

Let $B_e(o)$ be the adapter constructed from the selection for exit $o$. A valid file can still describe an unavailable supplier. The composition root owns readiness and the resources acquired during each attempt.

### Before accepting traffic

1. **Select.** Freeze the release, contracts, environment and inputs for this attempt. Validate the public files, registered implementations and scoped references. Fail early on incompatible contracts or missing inputs.
2. **Construct.** Build suppliers in dependency order. Register cleanup at acquisition, including partial construction. Inject their interfaces into CORE.
3. **Prepare.** Connect every entry to its handler. Entries can share a listener. Keep admissions closed until all required bindings and readiness checks succeed.
4. **Serve.** Admit traffic. On shutdown, stop admissions, drain or cancel active work according to the contracts, then release resources in reverse dependency order.

### Failure trace · prod

| Attempt | Resource state | Traffic |
| --- | --- | --- |
| Open MySQL | Store cleanup registered | Closed |
| Prepare SMTP | Partial mail session acquired | Closed |
| Mail setup fails | Release the partial session | Closed |
| Unwind | Close the store | Closed |
| Report | Name `exit.mailer` and the redacted cause | Closed |

On any startup failure, release every acquired resource exactly once. Continue even if a cleanup action fails. Preserve the initiating error and report cleanup errors separately. A retry begins a new attempt.

### Evidence for a release

Publish the release and MSP edition, the contracts and the architecture mapping IN, CORE and OUT. Document operations, inputs, outputs, failures, transports, timing, ordering and delivery. Show a successful start, a missing dependency, denied access to a variable and a partial failure with zero admitted requests. Static checks alone cannot demonstrate startup behavior.

## 9. Verify an implementation

The Users example defines three levels of evidence. A tool should state which level it checked and which environment it used.

### Public inspection

| Input | Expected observation |
| --- | --- |
| All three example environments | Three entries, two exits and five adapter declarations |
| `local` with no private files | `userStore` selects `memory` with an empty parameter map |
| `stage` with no process inputs | The inspector preserves `$DB_PASSWORD` and the integer `3306` |
| Missing `exit.userStore` or `adapter = "smtp"` on that port | Reject before construction |
| Literal password or unrecognized parameter | Reject without displaying the value |

### Runtime resolution

Use synthetic values in an isolated process. A valid stage selection needs `DB_PASSWORD`. Production also needs a public `DB_HOST` and a private `SMTP_PASSWORD`. A process value overrides the selected private file. An empty process value must fail. Requesting `SMTP_PASSWORD` from the store must fail before reading it.

### Users contracts and traffic

All three entries are synchronous HTTP exchanges. The example promises no automatic retries, ordering across calls or fixed completion time.

- `ReadUser` takes an ID and uses `UserStore.read`. Return a record with `id` and `email` (200) or a missing result (404). No mail is sent.
- `CreateUser` validates the email (400 on failure), calls `UserStore.create` and requests `Mailer.send`. Return the new ID (201). A duplicate (409) sends no mail. A store failure in either operation returns 503. A mail failure returns 503 and leaves a pending identity.
- `Login` takes no parameters. Return an interactive sign-in page (200) or an unavailable result (503). The browser owns subsequent interaction.

### Moving from MSA 0.2.0

Keep configuration format 2 and the mship release identity. Update the host to accept this edition and validate `[commands]` before changing the `msa` field. Move any previous tool-specific commands into the manifest, check for conflicts and retire the old file only after the new manifest is saved. Preserve port keys and plugs. Add public engine settings independently of private files. Older readers can reject the new edition.

### Moving from format 1

The historical `.msa/` loader reads format 1. Format 2 uses `.mship/` exclusively. Reconstruct the port inventory from published contracts, register adapters, then translate each environment separately. Map `outros` to `exit`, `fKey` to `pKey` and `cKey` to `adapter` where the contracts agree. Review references, defaults and shared entries explicitly. Never merge the two trees or silently downgrade.

## 10. Pack a public assembly report

Packing documents a release from public declarations. It requires no running host, credentials, application source or language model. A person can explain why the mship exists in a separate presentation.

### Inputs and ownership

A project initializer must create `.mship/msn/` without inventing a design. A designer can later add one MSN source and its rendered SVG with the same basename. A missing or empty directory means the project has no supplied design. An incomplete or ambiguous pair must produce a diagnostic before replacing any output. The assembly reader and host remain independent of the design files.

~~~text
packing/
├── msa_report.md
├── msn_design.svg
├── msn_design.png
├── presentation.md
├── presentation.svg
└── presentation.png
~~~

The first three names belong to the report generator. It must always write `msa_report.md` on success. With a supplied design, copy the original SVG byte for byte to `msn_design.svg`, rasterize that copy to `msn_design.png` and embed the SVG with a relative link in the report. Without a design, omit the images and say how to supply them. The last three names belong to the author. A generator must preserve the presentation and every unrelated file, including on repeated runs.

### Report contents

| Section | Required evidence |
| --- | --- |
| Identity | Mship name and version, MSA edition, format, default environment and inventory counts |
| Systemic view | Design availability, links to the supplied source and packed images when present |
| Entry layer | Entry key, contract, transport, declared HTTP mapping, arguments, browser support and any description |
| Exits layer | Exit key, contract, operations and any description |
| Adapters | Adapter key, direction, contracts, transport and parameter types |
| Plugs | Adapter selection and public parameters for each direction and key across all declared environments |

Validate every plug file and its matching public settings, including the default environment, before writing. Ignore runtime environment selection. Order keys and environments deterministically. Escape supplied text as data. Keep references unresolved and redact private parameters. Exclude command bodies and engine setting values. Never read the secrets directory, run project commands, instantiate adapters or contact a supplier.

An MSN analyzer can add a comparison of ship pins with port keys and a summary of declared walks and flows. Attribute this evidence to the design. A walk illustrates one scenario. Its visited exits do not establish that every request takes that path. A binding alone cannot establish an internal call, a response status or a live service's availability.

### Example

The Users assembly can produce a report without a schematic. Its `exit.userStore` row selects `memory` locally and `mysql` in stage and prod. The parameter schema identifies a secret password. Its value never appears in the report. A later packing run can add a diagram while preserving an existing `presentation.md`.

<div class="edition">Microships · Assembly · 0.3.0 · Released</div>
