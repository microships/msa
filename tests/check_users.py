"""Check the public Users example and the TOML embedded in the MSD paper."""

import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USERS = ROOT / "examples/users/.mship"
PAPER = (ROOT / "msd/intro.md").read_text(encoding="utf-8")
EXAMPLES = {
    "local": ("http://127.0.0.1:8080", "memory", "console"),
    "stage": ("https://stage.example.invalid", "mysql", "console"),
    "prod": ("https://users.example.invalid", "mysql", "smtp"),
}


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
        self.assertEqual(manifest["env"], "local")
        self.assertIn("MSA " + edition["version"], PAPER)
        self.assertIn("MSP " + edition["msp"], PAPER)

    def test_paper_examples(self):
        snippets = re.findall(r"^~~~toml\n(.*?)^~~~$", PAPER, re.M | re.S)
        paths = [
            "mship.toml",
            "configs/ports/entries.toml",
            "configs/ports/exits.toml",
            "configs/adapters.toml",
            "configs/plugs/stage.toml",
        ]
        self.assertEqual([tomllib.loads(s) for s in snippets], [read(p) for p in paths])

    def test_project_inputs(self):
        self.assertEqual(read("mship.toml")["commands"], {"run": ""})
        self.assertFalse((USERS / "mua.toml").exists())
        for env, size in (("local", 10), ("stage", 50), ("prod", 100)):
            settings = (USERS / "env" / f"{env}.env").read_text(encoding="utf-8")
            self.assertEqual(settings, f"USER_PAGE_SIZE={size}\n")

    def test_bindings(self):
        entries = read("configs/ports/entries.toml")
        exits = read("configs/ports/exits.toml")
        adapters = read("configs/adapters.toml")
        self.assertEqual(set(entries), {"readUser", "createUser", "login"})
        self.assertEqual(set(exits), {"userStore", "mailer"})
        self.assertEqual(len(adapters), 5)
        for env, (origin, store, mail) in EXAMPLES.items():
            with self.subTest(environment=env):
                plugs = read(f"configs/plugs/{env}.toml")
                self.assertEqual(set(plugs), {"entry", "exit"})
                self.assertEqual(plugs["exit"]["userStore"]["adapter"], store)
                self.assertEqual(plugs["exit"]["mailer"]["adapter"], mail)
                self.assertIn(f"| {env} | `{origin}` | {store} | {mail} |", PAPER)
                for direction, ports in (("entry", entries), ("exit", exits)):
                    self.assertEqual(plugs[direction].keys(), ports.keys())
                    for key, port in ports.items():
                        plug = plugs[direction][key]
                        adapter = adapters[plug["adapter"]]
                        self.assertEqual(adapter["direction"], direction)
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


if __name__ == "__main__":
    unittest.main()
