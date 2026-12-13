# Microship Assembly

**MSA 0.1.0-draft.1** defines how to bind a microship before it serves traffic. It builds on [MSP v0.1.2](https://github.com/microships/msp/tree/v0.1.2). This is an unpublished proposal. MUA v0.1.0 is an independent tool release.

- [Protocol](msd/intro.md) · IN, CORE, OUT, factory bindings, environment selection, secret injection and startup
- [Users example](examples/users/.msa) · local and stage profiles, no credentials
- [Acceptance cases](cases.md) · expected resolutions and failure paths
- [Implementation](https://github.com/microships/mua) · CLI and Go runtime

## Build the reference

Run from `assembly/msa` with MUD installed through MSDK. The historical `msd` command also works.

~~~sh
mud dist
mud pdf --hide-ui -o msd/dist/msa.pdf
~~~

Open `msd/dist/index.html`. The standalone HTML and PDF are local builds. Keep real secrets outside version control.

## Verify the example with MUA

~~~sh
(cd ../tools/mua && MSA_SPEC_DIR="$(cd ../../msa && pwd)" go test -count=1 ./pkg/msa -run TestMSADraft -v)
~~~

You can also run `mua -C examples/users profile vet local` and `mua -C examples/users profile vet stage` from this checkout.

The test uses temporary copies and synthetic values. It exercises the loader and example factory contracts without starting a server or contacting suppliers.

Copyright © 2026 Lucas Nicolás Masiero. All rights reserved. See [LICENSE](LICENSE).
