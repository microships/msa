# Microship Assembly

**MSA 0.3.0** describes a microship’s public ports, available adapters, per-environment plugs and scoped inputs. The host assembles these connections before admitting traffic. This edition targets [MSP 0.1.2](https://github.com/microships/msp/tree/v0.1.2) and configuration format 2.

- [Protocol](msd/intro.md) · Read the boundary, resolve a port, call an HTTP entry and handle startup failure.
- [Packing](msd/intro.md#10-pack-a-public-assembly-report) · Generate a public multi-environment report and keep the authored presentation separate.
- [Users example](examples/users/.mship) · Compare local, stage and prod without credentials or a running service.
- [Acceptance cases](cases.md) · Check a reader, a client and a host independently.
- [Edition metadata](version.json) · The protocol edition, configuration format and mship release advance independently.

## Project layout

The [manifest](examples/users/.mship/mship.toml) holds the release identity, default environment and optional `[commands]`. [Public engine defaults](examples/users/.mship/env) belong to one environment each. Plugs select adapters. Credentials stay private. See [section 2](msd/intro.md#2-select-an-assembly) for the suggested `bin/` composition root and `lib/entry`, `lib/core` and `lib/exit` boundaries.

## Build the reference

With MUD installed through MSDK, run these commands from this repository. The historical `msd` command also works.

~~~sh
mud dist
mud pdf --hide-ui -o msd/dist/msa.pdf
~~~

Open `msd/dist/index.html` and switch environments in the first figure. The PDF includes the comparison table. Generated files stay local.

## Verify the example

~~~sh
python3 tests/check_users.py
~~~

This check uses Python 3.11+ and the standard library. It compares the paper’s TOML with the public example and checks the three sets of bindings. It never loads private files, contacts suppliers or starts a service.

## Compatibility

MUA v0.1.0 and its Go loader use the previous [format 1 example](examples/users/.msa). That fixture remains in place for existing loader tests. MUA v0.3.0 targets MSA 0.3.0 and format 2 and exposes section 10 as `mua packing run`. Use `mua msa --version` to identify the protocol tag targeted by your CLI. See section 9 for migration guidance. The reference does not prescribe a CLI name or SDK package.

Copyright © 2026 Lucas Nicolás Masiero. All rights reserved. See [LICENSE](LICENSE).
