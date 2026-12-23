import support
"""Validate inspection hashes against functions extracted from actual upstream source."""
import ast
import importlib
import importlib.util
from pathlib import Path
import sys
import tempfile
from types import ModuleType
import unittest

ROOT = Path(__file__).resolve().parents[1]
if "custom_components.bambu_open_network" not in sys.modules:
    pkg = ModuleType("custom_components.bambu_open_network")
    pkg.__path__ = [str(ROOT / "custom_components/bambu_open_network")]
    sys.modules.setdefault("custom_components", ModuleType("custom_components"))
    sys.modules["custom_components.bambu_open_network"] = pkg
patch = importlib.import_module("custom_components.bambu_open_network.patch")

def extract(path, classname, names):
    source = path.read_text()
    cls = next(node for node in ast.parse(source).body if isinstance(node, ast.ClassDef)
               and node.name == classname)
    result = "class " + classname + ":\n"
    for node in cls.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in names:
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            result += "".join(source.splitlines(keepends=True)[start-1:node.end_lineno]) + "\n"
    return result

class ContractTests(unittest.TestCase):
    def load(self, tmp, release):
        fixtures = ROOT / "tests/fixtures" / release
        source = extract(fixtures / "upstream_bambu_client.py.txt", "BambuClient",
                         {"connect", "try_connection"})
        source += extract(fixtures / "upstream_print_fun.py.txt", "PrintFun",
                          {"mqtt_signature_required"})
        name = "reviewed_upstream_" + release.replace(".", "_")
        filename = Path(tmp) / f"{name}.py"
        filename.write_text(source)
        spec = importlib.util.spec_from_file_location(name, filename)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_reviewed_upstream_methods_match_inspect_contract(self):
        for release in ("v3.0.1", "v3.0.2"):
            with self.subTest(release), tempfile.TemporaryDirectory() as tmp:
                module = self.load(tmp, release)
                patch.check_contract(module, module)
                module.BambuClient.connect = self.load
                with self.assertRaises(patch.IncompatibleUpstream):
                    patch.check_contract(module, module)

    def test_methods_of_different_releases_do_not_mix(self):
        with tempfile.TemporaryDirectory() as tmp:
            old, new = self.load(tmp, "v3.0.1"), self.load(tmp, "v3.0.2")
            new.BambuClient.try_connection = old.BambuClient.try_connection
            with self.assertRaises(patch.IncompatibleUpstream):
                patch.check_contract(new, new)
