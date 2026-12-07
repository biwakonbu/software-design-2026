"""Run the lesson 11 tree-calculator tests from the repository test suite."""
from pathlib import Path
import importlib.util
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'examples' / '11-tree-calculator'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclass annotations and `import calc11` resolve here
    spec.loader.exec_module(module)
    return module


# The example's own tests use `import calc11`; register the module under that name first.
load('calc11', FOLDER / 'calc11.py')
EXAMPLE_TESTS = load('example_test_calc11', FOLDER / 'test_calc11.py')


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromModule(EXAMPLE_TESTS)


if __name__ == '__main__':
    unittest.main()
