<link rel="stylesheet" href="assets/assembly.css">

# Microship Assembly

<div class="edition">MSA 0.4.0 · Released · Format 3 · MSP 0.1.2 baseline</div>

<nav class="topics" aria-label="Assembly topics">
<a href="#2-select-an-assembly">Layout</a><a href="#3-declare-ports">Ports</a><a href="#4-register-adapters">Adapters</a><a href="#5-plug-adapters-into-ports">Plugs</a><a href="#9-verify-an-implementation">Migration</a><a href="#10-component-data-and-flow">C · D · F</a><a href="#11-calculate-structural-metrics">Metrics</a><a href="#12-pack-a-public-assembly-report">Packing</a><a href="#13-read-the-package-index">Index</a>
</nav>

## 1. Read the boundary

MSA defines how to assemble a microship. **Users** is a worked example throughout this specification. Its business rules, contract names and adapters belong to the example.

A caller wants to read a user. It needs an entry, an address and an ID. The service needs a store that can read records. Both sides can discover their connection points without seeing how CORE implements the lookup.

<div class="figure-controls">
<fieldset><legend>Users · environment</legend>
<label><input type="radio" name="msa-env" id="msa-local" checked> local</label>
<label><input type="radio" name="msa-env" id="msa-stage"> stage</label>
<label><input type="radio" name="msa-env" id="msa-production"> production</label>
</fieldset>
<label><input type="checkbox" id="msa-pause"> Pause traffic</label>
<label class="zoom"><input type="checkbox" id="msa-zoom"> Enlarge diagrams</label>
</div>

![Three entries reach an encapsulated core. The store and mail adapters change with the environment.](assets/users.svg)

| Environment | Entry origin | userStore | mailer |
| --- | --- | --- | --- |
| local | `http://127.0.0.1:8080` | memory | console |
| stage | `https://stage.example.invalid` | mysql | console |
| production | `https://users.example.invalid` | mysql | smtp |

### Follow the initiator

- **Entry** exposes entries. A caller starts a flow through `readUser`. The record comes back on the same exchange.
- **CORE** owns the behavior. The public inventory reveals neither its internal components nor its control flow.
- **Exit** exposes exits. Users initiates a separate interaction through `userStore`. MSP 0.1.2 calls this required interface an *outro*. A reply to a caller never creates an exit.

### Scope and authority

MSP 0.1.2 section 4 defines beta conformance. **Must** describes a requirement of this edition. MUA 0.3.0 reads the released format 2. Format 3 requires a compatible reader. The MUA commands below illustrate one implementation.

## 2. Select an assembly

The assembly lives under one root, `.mship/`. Read `mship.toml` for identity and startup selection. In each area, `ports.toml` says what connects, `adapters.toml` lists implementations and `plugs/` selects one for each environment.

~~~text
.mship/
├── mship.toml                      authored manifest
├── meta.toml                       calculated metrics
├── variables/                      public engine settings
│   ├── local.env
│   ├── stage.env
│   └── production.env
├── secrets/                        private, never packed
│   └── <env>.env
├── config/
│   ├── entry/
│   │   ├── ports.toml
│   │   ├── adapters.toml
│   │   └── plugs/
│   │       ├── local.toml
│   │       ├── stage.toml
│   │       └── production.toml
│   └── exit/
│       ├── ports.toml
│       ├── adapters.toml
│       └── plugs/
│           ├── local.toml
│           ├── stage.toml
│           └── production.toml
├── docs/
│   ├── component-diagram.md
│   ├── data-diagram.md
│   └── flow-diagram.md
└── msn/                            optional design
    ├── <design>.msn
    └── <design>.svg
~~~

A new project starts with the three public settings files, both inventories and catalogs, six plug files, three Markdown outlines and empty `secrets/` and `msn/` directories. An empty TOML file is a valid empty table. Generate `meta.toml` independently or during packing. The host can start without documentation, metrics or a schematic.

### Identify the release

~~~toml
name = "users"
version = "1.0.0"
msa = "0.4.0"
format = 3
env = "local"

[commands]
run = ""
vet = "mua vet --all"
meta = "mua meta run"
packing = "mua packing run"
all = "mua vet --all && mua packing run"
~~~

`name` identifies the mship. `version` identifies its release. `msa` names the required protocol edition and `format` the integer configuration format. These four fields are required. A reader must reject unsupported editions and formats. The optional `env` selects a project default.

### Keep commands in one manifest

The optional `[commands]` table holds public project tasks. Keys follow the identifier grammar below. Each value must be a string without NUL. An omitted or empty `run` leaves execution unconfigured. For example, a Go project could set `run = "go run ./bin"`. A command runner defines how to invoke a task and append arguments. Only an explicit request to run a trusted command permits execution.

A reader must validate this table without evaluating it. Declaring a command grants no permission to resolve inputs. An executed command can use the invoking user’s privileges and inherited process environment. Keep credentials out of scripts. Omit command bodies from assembly reports. A host can discard this table after validation.

### Select exactly one environment

1. Take the first nonempty selection in this order — explicit host input, process `MSA_ENV`, manifest `env`, then `local`.
2. Require exactly `local`, `stage` or `production`. Each value is case-sensitive. The same three names apply to variables, secrets and both plug directories. Fail on unsupported selections. Never fall back to another environment.
3. Resolve both areas under `config/`. In each one, load `ports.toml`, `adapters.toml` and `plugs/<env>.toml`. Require matching public settings in `variables/<env>.env`. Only the runtime can resolve authorized private inputs from `secrets/<env>.env` or its process.
4. Freeze that selection. Reject missing public files, paths leaving `.mship/` and links to other files. TOML and line files use UTF-8.

### Configure the engine

Commit one public file per environment. A file with only comments is valid. Users sets `USER_PAGE_SIZE=10` locally, `50` in stage and `100` in production. The local file contains one line.

~~~dotenv
USER_PAGE_SIZE=10
~~~

Read UTF-8 lines of `NAME=value`. Ignore blank lines and lines beginning with `#`. Split at the first equals sign and preserve the value literally. Names must match `[A-Za-z_][A-Za-z0-9_]*`. Reject duplicates, malformed lines, NUL and the reserved selector `MSA_ENV`. Never source this file in a shell, expand variables or export its contents to the process.

The host defines allowed engine names, types, defaults and constraints. For those names a present process value overrides the file, even when empty. Validate the result before starting CORE. Missing required settings and invalid values must fail startup. Keep this namespace separate from private inputs and adapter parameters. A public file cannot resolve a plug reference or grant permission to read a process variable.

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

A port describes the interface at the boundary. Its identity is the pair **(direction, pKey)**. A name may occur once in each direction. The parent directory gives the direction. Each top-level table names one port.

### Entry · config/entry/ports.toml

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

### Exit · config/exit/ports.toml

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

Each adapter has a local key, `aKey`. The host registers implementations by `(direction, aKey)`. One adapter may implement several contracts. The directory determines the direction once.

### config/entry/adapters.toml

~~~toml
[httpServer]
implements = ["ReadUser", "CreateUser", "Login"]
transport = "http"
params = { origin = "string" }
~~~

### config/exit/adapters.toml

~~~toml
[memory]
implements = ["UserStore"]

[mysql]
implements = ["UserStore"]
[mysql.params]
host = "string"
port = "integer"
database = "string"
username = "string"
password = "secret"

[console]
implements = ["Mailer"]

[smtp]
implements = ["Mailer"]
params = { relay = "string", password = "secret" }
~~~

### Check compatibility

1. Look up the adapter only in the port’s area. Reject a redundant `direction` field. The nonempty, duplicate-free `implements` list must name contracts from that area and include the target contract.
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

### config/entry/plugs/stage.toml

~~~toml
[readUser]
adapter = "httpServer"
origin = "https://stage.example.invalid"

[createUser]
adapter = "httpServer"
origin = "https://stage.example.invalid"

[login]
adapter = "httpServer"
origin = "https://stage.example.invalid"
~~~

### config/exit/plugs/stage.toml

~~~toml
[userStore]
adapter = "mysql"
host = "db.stage.example.invalid"
port = 3306
database = "users"
username = "users_app"
password = "$DB_PASSWORD"

[mailer]
adapter = "console"
~~~

### Decode a selection

- Require exactly one top-level table per port in that area. Reject missing, duplicate, nested or undeclared bindings. An area with zero ports has an empty plug file for each environment.
- For `config/exit/plugs/stage.toml`, the directory gives `d = exit` and the file selects `stage`. The table `[userStore]` gives `pKey = userStore`. Its literal `adapter` gives `aKey = mysql`. All other fields form the flat parameter map `aValue`.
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

### Failure trace · production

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

### Moving from MSA 0.3.0 · format 2

Prepare a separate copy. A reader must reject unsupported versions, mixed layouts and ambiguous renames. Never combine the two formats during lookup.

| Format 2 | Format 3 |
| --- | --- |
| `mship.toml` | Preserve release identity and commands. Set `msa = "0.4.0"` and `format = 3` only for a compatible host. |
| `env/<env>.env` | Move public settings to `variables/<env>.env`. |
| `prod` | Rename the selector, filenames and deployment settings to `production`. Check for collisions first. |
| `configs/ports/entries.toml` and `exits.toml` | Move to `config/entry/ports.toml` and `config/exit/ports.toml`. |
| `configs/adapters.toml` | Split by `direction`, then remove that field. Keep adapter keys and schemas. |
| `configs/plugs/<env>.toml` | Split by area. Turn `[exit.userStore]` into `[userStore]` in the exit file. Preserve the parameters and unresolved references. |
| `secrets/` | Provision private inputs under the selected names outside the public migration. |
| `msn/` | Retain the optional design pair. Add the three `docs/` files and regenerate metrics. |

Compare resolved public bindings by area, key and environment before switching hosts. Verify startup and failure behavior with isolated test inputs. Keep the previous assembly available for rollback. The historical `.msa/` format 1 loader remains independent.

## 10. Component, data and flow

The **C, D and F diagrams** answer three questions about the same release. Keep them in `.mship/docs/` as public Markdown. Use the same keys as the port inventories. Keep C and the MSN schematic aligned with the implementation when changing Core. Mermaid diagrams and explanatory text can coexist in each file.

![C names components, D names records, F follows the createUser path and identifies its write.](assets/cdf.svg)

| File | What to show | Users example |
| --- | --- | --- |
| `component-diagram.md` · C | The backbone. Identify Entry, Core and Exit, ownership and directed connections. | `createUser` reaches `register`, which can call `store` and `mail`. |
| `data-diagram.md` · D | Logical entity–relationship diagram (ERD) of persisted state. Include keys, cardinality, constraints and ownership. | A user owns one identity. Email is unique. |
| `flow-diagram.md` · F | Trace each entry through C in time. Mark reads, writes and transaction boundaries against D. Show branches, failures and results. | Create records before sending mail. A failed send leaves a pending identity. |

### Follow one request

1. Find `createUser` on C. The HTTP handler sends a registration command to Core.
2. Find `USER` and `IDENTITY` on D. The store writes both in one transaction.
3. Follow F. A duplicate email ends with 409 before sending mail. A committed write followed by a mail failure ends with 503 and leaves the records intact.

A flow may touch no data. `login` returns a page without visiting an exit. If the whole service is stateless, write that explicitly in D. An internal handoff adds no public port.

### Authoring contract

For a complete report supply all three nonempty documents, including an explicit statement for an inapplicable view. Use relative links inside `docs/`. Keep implementation notes, private addresses and credentials outside the public diagrams. The optional MSN design supplies machine-readable topology. A diagram in Markdown can explain the model independently of any MSN engine.

## 11. Calculate structural metrics

`mua meta run` validates all environments and regenerates only `.mship/meta.toml`. It needs neither C, D and F nor a raster converter. Packing runs the same calculation. Startup ignores the results. Both operations preserve the authored `mship.toml`.

~~~toml
[entry]
pins = 3
adapters = 1

[core]
components = 5
connections = 3
interconnectivity = 0.15

[exit]
pins = 2
adapters = 4
~~~

### Entry and Exit

**MSN is the structural source.** Count root inputs and outputs in `.msn`. Compare exact keys with each `ports.toml`. On mismatch, report the side and differing keys. Stop packing before replacing files.

$$
I_{\mathrm{MSN}}=I_{\mathrm{MSA}},\qquad O_{\mathrm{MSN}}=O_{\mathrm{MSA}}
$$

Count adapter keys in each `adapters.toml`. Users has one HTTP adapter for three entries and four candidates for two exits. Environment selections leave these totals unchanged.

### Core

Count interface, concrete and flow-control leaves recursively inside `CORE`. Count an inline wrapper stack once at its public target. Exclude areas, pins, traces and external adapters.

Let $n$ be the number of leaves and $A$ the set of distinct ordered pairs of different leaves connected by direct initiation inside Core. Follow the same pin across its two faces until reaching the next leaf. Collapse parallel traces and exclude return channels. A connection in each initiating direction gives two pairs.

$$
\mathrm{connections}=|A|,\qquad
\mathrm{interconnectivity}=\frac{|A|}{n(n-1)}\quad(n\ge2)
$$

Users has five leaves. The pairs are `lookup → store`, `register → store` and `register → mail`. The isolated `signIn` operation counts as a component. The density is $3/20=0.15$. Round to six decimal places, with ties rounded up.

### Unknown and empty are different

- Without MSN, label MSA port counts unverified and omit `[core]`. With MSN, require one `CORE` area. A placeholder models one leaf.
- If Core membership is clear but initiation cannot be determined, emit only `components`. For fewer than two leaves, omit `interconnectivity`. Two or more known leaves with no connections give zero.
- An absent field means unavailable. Never infer structure from the drawing or implementation. MST owns microship types.

## 12. Pack a public assembly report

**The only input root is `.mship/`.** Packing can run on a copy of that directory without the application, a running host, a database or an external service. Output lives alongside it in `packing/`.

### Input and output contract

| Public source | Use |
| --- | --- |
| `mship.toml` | Release, format and default environment. Exclude command bodies. |
| `config/entry/` and `config/exit/` | Both inventories, schemas and all six plug files. Preserve public tokens. Redact secret parameters. |
| `variables/` | Validate all three files. Omit values from the report. |
| `docs/` | Include C, D and F in that order. Keep their relative links valid in the package. |
| `msn/` | Optional matching MSN and SVG files. Verify external pin keys per direction. Read topology from the `.msn` file. Use the SVG for presentation only. |

`secrets/` is outside the input set. Never enumerate or open it, resolve references, consult process overrides, invoke application commands, load adapters, follow external links or fetch assets. Ignore existing `meta.toml` as evidence. Treat public strings and diagrams as data.

### Publish the result

~~~text
.mship/meta.toml          regenerated measurements
packing/
├── schema.json           asset index, version 1
├── info.md               generated presentation
├── cover.svg             Entry · Core · Exit overview
├── meta.toml             identical metrics snapshot
├── msa_report.md         contracts and environment matrix
├── docs/                 the three authored Markdown diagrams
├── msn_design.msn        optional schematic source
├── msn_design.svg        optional matching drawing
└── msn_design.png        optional raster copy
~~~

1. Validate the public input set, both areas and the three environments. A missing or empty `msn/` is valid. Reject an incomplete pair, multiple designs, mismatched pin keys, unsupported links or a failed conversion before replacing outputs.
2. Generate a report with release identity, counts, entry calls and arguments, required exit operations, adapter schemas, bindings by environment and links to the packaged diagrams. Show unavailable measurements explicitly. Copy the supplied SVG byte for byte and embed it with a relative link when present.
3. Prepare metrics and generated files together. Use deterministic key order and the environment order `local`, `stage`, `production`. Install the index last after all checks succeed. Remove obsolete generated design outputs when a pair is deliberately removed. Preserve author-owned presentations and all unrelated files.

## 13. Read the package index

`packing/schema.json` is a versioned inventory of local assets. A reader opens `presentation` for a summary, `report` for bindings and `metadata` for measurements. A gallery can show `cover` before it loads the detailed `circuitry-cover`. The protocol edition, assembly format, component version and index version evolve independently.

~~~json
{
  "schemaVersion": 1,
  "name": "users",
  "version": "1.0.0",
  "msa": "0.4.0",
  "format": 3,
  "environments": ["local", "stage", "production"],
  "presentation": "info.md",
  "cover": "cover.svg",
  "circuitry-cover": "msn_design.svg",
  "report": "msa_report.md",
  "metadata": "meta.toml",
  "diagrams": {
    "component": "docs/component-diagram.md",
    "data": "docs/data-diagram.md",
    "flow": "docs/flow-diagram.md"
  },
  "circuit": {
    "source": "msn_design.msn",
    "svg": "msn_design.svg",
    "png": "msn_design.png"
  }
}
~~~

- **Paths** resolve from the directory containing the index. Each must identify a regular file inside the package. Exclude URLs, absolute paths, traversal and links. Consumers should reject unknown index versions.
- **Without a design** set `circuitry-cover` and `circuit` to JSON `null`. Keep the general cover, diagrams and presentation. Mark pin counts unverified.
- **Ownership** reserves the generated paths in section 12. Keep hand-written presentations in `presentation.md` and their artwork in `presentation.svg` or `presentation.png`. Resolve collisions with existing authored files before generating a first index.

### Try the workflow with MUA

~~~sh
mua init sample --scaffold
mua meta run
mua packing run
~~~

In a new project, `mua run --task all` validates and packs in one step. The task uses the `mua` executable on PATH. A design requires a compatible `mus static` and packing its PNG requires `rsvg-convert`. Review the public source, Markdown and images before sharing. The report describes the supplied design. Implementation checks and runtime readiness remain separate.

<div class="edition">Microships · Assembly · 0.4.0 · Format 3</div>
