"""Small experiment with a complete relation and a separately authored oracle."""
from itertools import product
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

STATES = ("Open", "InProgress", "Done")
EVENTS = ("Start", "Finish")
ROWS = (
    ("Open", "Start", "InProgress"), ("Open", "Finish", None),
    ("InProgress", "Start", None), ("InProgress", "Finish", "Done"),
    ("Done", "Start", None), ("Done", "Finish", None),
)
ORACLE = """
#[test]
fn contract() {
    use State::{Open, InProgress, Done};
    use Event::{Start, Finish};
    assert_eq!(step(Open, Start), Some(InProgress));
    assert_eq!(step(Open, Finish), None);
    assert_eq!(step(InProgress, Start), None);
    assert_eq!(step(InProgress, Finish), Some(Done));
    assert_eq!(step(Done, Start), None);
    assert_eq!(step(Done, Finish), None);
}
"""


def generate(rows):
    table = {}
    for state, event, target in rows:
        if state not in STATES or event not in EVENTS or target not in (*STATES, None):
            raise ValueError("unknown")
        if (state, event) in table:
            raise ValueError("duplicate")
        table[state, event] = target
    arms = []
    for state, event in product(STATES, EVENTS):
        if (state, event) not in table:
            raise ValueError("missing")
        target = table[state, event]
        result = "None" if target is None else f"Some(State::{target})"
        arms.append(f"(State::{state},Event::{event})=>{result},")
    return ("#![forbid(unsafe_code)]\n#[derive(Debug,PartialEq)] enum State{Open,InProgress,Done}\n"
            "enum Event{Start,Finish}\nfn step(s:State,e:Event)->Option<State>{match (s,e){"
            + "".join(arms) + "}}\n")


class Transitions(unittest.TestCase):
    def trial(self, rows, mutated=False):
        with TemporaryDirectory() as work:
            source = Path(work) / "lib.rs"
            source.write_text(generate(rows))
            subprocess.run(["rustfmt", "--edition", "2024", "lib.rs"], cwd=work, check=True)
            output = source.read_bytes()
            source.write_bytes(output + ORACLE.encode())
            subprocess.run(["rustc", "--edition=2024", "-Dwarnings", "--test", "lib.rs",
                            "-o", "check"], cwd=work, check=True)
            result = subprocess.run(["./check"], cwd=work, capture_output=True)
            self.assertEqual(result.returncode, 101 if mutated else 0, result)
            self.assertIn(b"assertion" if mutated else b"1 passed", result.stdout)
            return output

    def test_order(self):
        self.assertEqual(self.trial(ROWS), self.trial(reversed(ROWS)))

    def test_mutations(self):
        self.trial((("Open", "Start", None),) + ROWS[1:], True)
        self.trial(ROWS[:1] + (("Open", "Finish", "Done"),) + ROWS[2:], True)

    def test_invalid(self):
        for rows, error in ((ROWS[1:], "missing"), (ROWS * 2, "duplicate"),
                            (ROWS + (("Open", "Other", None),), "unknown")):
            with self.assertRaisesRegex(ValueError, error):
                generate(rows)
