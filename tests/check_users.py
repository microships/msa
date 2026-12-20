"""Check the public format 3 fixture and examples embedded in the MSA paper."""

import json
import re
import tomllib
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
USERS = ROOT / "examples/users/.mship"
PAPER = (ROOT / "msd/intro.md").read_text(encoding="utf-8")
EXAMPLES = {
    "local": ("http://127.0.0.1:8080", "memory", "console", 10),
    "stage": ("https://stage.example.invalid", "mysql", "console", 50),
    "production": ("https://users.example.invalid", "mysql", "smtp", 100),
}
AREAS = ("entry", "exit")


def read(path):
    with (USERS / path).open("rb") as source:
        return tomllib.load(source)


class Users(unittest.TestCase):
    def test_edition(self):
        edition = json.loads((ROOT / "version.json").read_text(encoding="utf-8"))
        if edition["status"] == "released":
            self.assertRegex(edition["version"], r"^\d+\.\d+\.\d+$")
            self.assertIn(f'MSA {edition["version"]} · Released', PAPER)
        manifest = read("mship.toml")
        self.assertEqual(manifest["msa"], edition["version"])
        self.assertEqual(manifest["format"], edition["configFormat"])
        self.assertEqual(manifest["format"], 3)
        self.assertEqual(manifest["env"], "local")
        self.assertIn("MSA " + edition["version"], PAPER)
        self.assertIn("MSP " + edition["msp"], PAPER)

    def test_paper_examples(self):
        snippets = re.findall(r"^~~~toml\n(.*?)^~~~$", PAPER, re.M | re.S)
        paths = ["mship.toml"]
        for filename in ("ports.toml", "adapters.toml", "plugs/stage.toml"):
            paths.extend(f"config/{area}/{filename}" for area in AREAS)
        paths.append("meta.toml")
        self.assertEqual([tomllib.loads(s) for s in snippets], [read(p) for p in paths])

    def test_package_index(self):
        index = json.loads(re.search(r"^~~~json\n(.*?)^~~~$", PAPER, re.M | re.S)[1])
        self.assertEqual(index["schemaVersion"], 1)
        for key in ("name", "version", "msa", "format"):
            self.assertEqual(index[key], read("mship.toml")[key])
        self.assertEqual(index["environments"], list(EXAMPLES))
        self.assertEqual(index["circuitry-cover"], index["circuit"]["svg"])
        self.assertEqual(index["presentation"], "info.md")
        self.assertEqual(index["cover"], "cover.svg")
        self.assertEqual(index["diagrams"], {
            view: f"docs/{view}-diagram.md" for view in ("component", "data", "flow")
        })

    def test_project_inputs(self):
        self.assertEqual(read("mship.toml")["commands"], {
            "run": "", "vet": "mua vet --all", "meta": "mua meta run",
            "packing": "mua packing run", "all": "mua vet --all && mua packing run",
        })
        for legacy in ("mua.toml", "env", "configs"):
            self.assertFalse((USERS / legacy).exists())
        settings = USERS / "variables"
        self.assertEqual({p.name for p in settings.iterdir()}, {f"{e}.env" for e in EXAMPLES})
        for env, (_, _, _, size) in EXAMPLES.items():
            self.assertEqual((settings / f"{env}.env").read_text(), f"USER_PAGE_SIZE={size}\n")

    def test_bindings(self):
        expected_ports = {"entry": {"readUser", "createUser", "login"},
                          "exit": {"userStore", "mailer"}}
        for direction in AREAS:
            area = Path("config") / direction
            ports = read(area / "ports.toml")
            adapters = read(area / "adapters.toml")
            self.assertEqual(set(ports), expected_ports[direction])
            self.assertEqual({p.name for p in (USERS / area / "plugs").iterdir()},
                             {f"{e}.toml" for e in EXAMPLES})
            for adapter in adapters.values():
                self.assertNotIn("direction", adapter)
                self.assertLessEqual(set(adapter["implements"]), {p["contract"] for p in ports.values()})
            for env, (origin, store, mail, _) in EXAMPLES.items():
                with self.subTest(direction=direction, env=env):
                    plugs = read(area / "plugs" / f"{env}.toml")
                    self.assertEqual(plugs.keys(), ports.keys())
                    self.assertIn(f"| {env} | `{origin}` | {store} | {mail} |", PAPER)
                    if direction == "exit":
                        self.assertEqual(plugs["userStore"]["adapter"], store)
                        self.assertEqual(plugs["mailer"]["adapter"], mail)
                    for key, port in ports.items():
                        plug = plugs[key]
                        adapter = adapters[plug["adapter"]]
                        self.assertIn(port["contract"], adapter["implements"])
                        self.assertEqual(adapter.get("transport"), port.get("transport"))
                        if direction == "entry":
                            self.assertEqual(plug["origin"], origin)
                        params = adapter.get("params", {})
                        self.assertEqual(plug.keys() - {"adapter"}, params.keys())
                        for field, kind in params.items():
                            value = plug[field]
                            if kind == "secret":
                                self.assertEqual(value, {"userStore": "$DB_PASSWORD",
                                                         "mailer": "$SMTP_PASSWORD"}[key])
                            else:
                                self.assertIs(type(value), {"string": str, "integer": int}[kind])

    def test_design_and_inventory(self):
        # This fixture uses single-line root port declarations and direct leaf-to-leaf
        # connections. These assertions are specific to Users, not a general MSN parser.
        source = (USERS / "msn/users.msn").read_text()
        drawing = ElementTree.parse(USERS / "msn/users.svg").getroot()
        self.assertEqual(drawing.get("aria-label"), read("mship.toml")["name"])
        meta = read("meta.toml")
        self.assertEqual(set(meta), {"entry", "core", "exit"})
        for direction, keyword in (("entry", "input"), ("exit", "output")):
            pins = re.findall(rf"^  {keyword} (\w+)", source, re.M)
            self.assertCountEqual(pins, read(f"config/{direction}/ports.toml").keys())
            adapters = read(f"config/{direction}/adapters.toml")
            self.assertEqual(meta[direction], {"pins": len(pins), "adapters": len(adapters)})
        core = source.split("  area CORE {", 1)[1].split("\n  }", 1)[0]
        leaves = re.findall(r"^    [icf] (\w+) \{", core, re.M)
        self.assertCountEqual(leaves, ["lookup", "register", "signIn", "store", "mail"])
        pairs = set(re.findall(r"^    (\w+)\.\w+ -> (\w+)\.\w+$", core, re.M))
        self.assertEqual(pairs, {("lookup", "store"), ("register", "store"), ("register", "mail")})
        self.assertEqual(meta["core"], {"components": 5, "connections": 3, "interconnectivity": 3/20})

    def test_diagrams(self):
        docs = USERS / "docs"
        component = (docs / "component-diagram.md").read_text()
        data = (docs / "data-diagram.md").read_text()
        flow = (docs / "flow-diagram.md").read_text()
        self.assertIn("flowchart LR", component)
        self.assertIn("erDiagram", data)
        self.assertIn("USER ||--|| IDENTITY", data)
        for direction in AREAS:
            for key in read(f"config/{direction}/ports.toml"):
                self.assertIn(key, component)
        entries = read("config/entry/ports.toml")
        self.assertCountEqual(re.findall(r"^## (\w+)$", flow, re.M), entries.keys())
        self.assertEqual(flow.count("sequenceDiagram"), len(entries))


if __name__ == "__main__":
    unittest.main()
