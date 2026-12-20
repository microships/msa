# Microship Assembly

**MSA 0.4.0 · released format 3.** The protocol applies to any microship. The Users example illustrates one implementation. A microship describes its public contracts, implementations, settings and design inside `.mship/`. Entry and Exit each own their ports, adapters and environment plugs.

The [released MSA 0.3.0](https://github.com/microships/msa/tree/v0.3.0) remains the format 2 reference for MUA 0.3.0. Use that tag for existing deployments. MUA 0.4.0 implements public format 3 operations and preserves format 2 support. The release retains the [MSP 0.1.2](https://github.com/microships/msp/tree/v0.1.2) conformance requirements.

- [Protocol](msd/intro.md) · Read the boundary, select an environment, call a port and start or unwind the host.
- [Users assembly](examples/users/.mship) · Compare `local`, `stage` and `production`. The [manifest](examples/users/.mship/mship.toml) contains release identity and tasks. [Metrics](examples/users/.mship/meta.toml) are derived.
- [Component](examples/users/.mship/docs/component-diagram.md), [Data](examples/users/.mship/docs/data-diagram.md) and [Flow](examples/users/.mship/docs/flow-diagram.md) · Follow registration across the system and its persisted records.
- [Schematic](examples/users/.mship/msn/users.msn) · Inspect the [MSN drawing](examples/users/.mship/msn/users.svg) behind the five Core leaves and three directed connections. The MSN source owns topology. Port inventories cross-check its public pins. Adapter catalogs supply the implementation counts.
- [Packing](msd/intro.md#12-pack-a-public-assembly-report) · Produce a portable report from public inputs alone. The [package index](msd/intro.md#13-read-the-package-index) links the presentation, covers, report, metrics and diagrams.
- [Acceptance cases](cases.md) · Check the reader, client, host and proposed packer separately.

## Try format 3

With MUA 0.4.0 on PATH, run these commands in a new empty directory.

~~~sh
mua init sample --scaffold
mua meta run
mua packing run
~~~

Open `packing/info.md` or read `packing/schema.json`. Use `mua run --task all` to validate and pack together. Only projects with a design need MUS and librsvg. Review public documents and artwork before sharing the package.

## Build and verify

~~~sh
python3 tests/check_users.py
make dist
mud pdf --hide-ui -o msd/dist/msa.pdf
~~~

The Python 3.11+ checks compare the paper with the public fixture, its six plug files, diagrams and metrics. They never inspect private inputs or start a service. The [edition metadata](version.json) belongs to the protocol. The example manifest identifies a separate component release.

To verify or regenerate the optional example drawing with MUS and Render 2.1.0, run

~~~sh
mus vet examples/users/.mship/msn/users.msn
mus static examples/users/.mship/msn/users.msn --engine 2.1.0 --theme inherited -o examples/users/.mship/msn/users.svg
~~~

Open `msd/dist/index.html` to switch environments. The PDF includes a static comparison. Generated publication files stay local. The historical [format 1 fixture](examples/users/.msa) remains available for the original loader.

## Reference index

[Open the GitHub references](msd/index.toml). Run `make dist` to build `msd/dist/index.html` and `msd/dist/index.toml` together. The source index on `main` supports discovery. Resolve stable Git tags for the actual reading list or use the edition required by the component. See the [developer guide](https://github.com/microships/agents/blob/main/developer.md).

Copyright © 2026 Lucas Nicolás Masiero. All rights reserved. See [LICENSE](LICENSE).
