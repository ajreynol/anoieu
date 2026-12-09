#!/usr/bin/env python3
"""End-to-end cases for anoieu-fuzz, the fuzzer.

A fuzzer is a program whose output is other people's bugs, which makes it the
one component here that cannot be tested against what it finds: a suite that
asserted "ethos crashes on this" would go green or red for reasons that are
nothing to do with this repository, and would need ethos built to run at all.

So this tests the *harness* rather than the findings, against checkers written
here -- two dozen lines of Python apiece, with the interface a real checker
has. Each one is a checker whose answers are known, which is what lets a case
say "these two disagree and anoieu-fuzz noticed" and mean it.

    python3 tests/fuzz_cases.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from anoieu_fuzz.checkers import classify, from_config, load_config  # noqa: E402
from anoieu_fuzz.codes import CODES, KIND_TO_CODE  # noqa: E402
from anoieu_fuzz.gen import (  # noqa: E402
    Case,
    unwrap,
    absolutize,
    generate,
    reformat,
    split_commands,
)
from anoieu_fuzz.triage import Corpus, Finding, judge, shrink  # noqa: E402
from anoieu_fuzz import report as reporting  # noqa: E402
from anoieu_analyzer.reporting import koine  # noqa: E402

# A checker that accepts anything whose parentheses balance. It stands for the
# permissive side of a disagreement.
LENIENT = """import sys
text = open(sys.argv[-1]).read()
if text.count("(") != text.count(")"):
    sys.stderr.write("Error: unbalanced\\n"); sys.exit(1)
print("correct")
"""

# ... and one that also refuses a command it does not implement, the way a
# checker with a smaller parser does.
STRICT = """import sys
text = open(sys.argv[-1]).read()
if text.count("(") != text.count(")"):
    sys.stderr.write("Error: unbalanced\\n"); sys.exit(1)
if "declare-fun" in text:
    sys.stderr.write("Error: declare-fun is not a command\\n")
    print("incorrect"); sys.exit(1)
print("correct")
"""

# A checker that dies the way a checker dies: no diagnostic, just a status.
FRAGILE = """import sys
text = open(sys.argv[-1]).read()
if "boom" in text:
    sys.exit(3)
print("correct")
"""

SLOW = """import time
time.sleep(30)
print("correct")
"""

# What ethos and logos actually print, so that `classify` is tested against the
# strings it was written for rather than against a description of them.
ETHOS_OK = ("correct\n", "", 0)
ETHOS_ERR = (
    "",
    "Fatal failure within void ethos::Lexer::parseError(const std::string&, bool) at "
    "/x/src/lexer.cpp:88\nError: /tmp/case.cpc:2.0: Expected KEYWORD, got `` (EOF).\n",
    -6,
)
ETHOS_INTERNAL = (
    "",
    "Fatal failure within void ethos::TypeChecker::setLiteralTypeRule(...) at /x/t.cpp:53\n"
    "TypeChecker::setTypeRule: cannot set type rule for kind NUMERAL to S2\n",
    -6,
)
ETHOS_CRASH = ("", "terminate called after throwing an instance of 'std::length_error'\n", -6)
LOGOS_BAD = (
    "incorrect\n",
    "Error: every proof command executed without getting stuck, but the final state "
    "after step @p2 is not a closed proof of false.\n",
    1,
)
LOGOS_PARSE = ("", "Error parsing proof: offset 21: expected ')'\n", 1)
LOGOS_PARTIAL = ("incomplete\n", "Error: assumption 0 has no SMT-LIB translation\n", 2)
# ... and what an SMT-LIB solver prints, for `--mode smt2`.
CVC5_UNSAT = ("unsat\n", "", 0)
CVC5_ERR = ('(error "Parse Error: /tmp/a.smt2:3.14: invalid argument \'007\'")\n', "", 1)

# A solver that always answers `sat`, and one that answers `unsat` but refuses
# a numeral with a leading zero: two front ends reading one script apart.
SAT_SOLVER = """import sys
print("sat")
"""
UNSAT_SOLVER = """import sys
text = open(sys.argv[-1]).read()
if "007" in text:
    print('(error "Parse Error: invalid numeral 007")'); sys.exit(1)
print("unsat")
"""


def write(directory: str, name: str, text: str) -> str:
    path = os.path.join(directory, name)
    with open(path, "w") as f:
        f.write(text)
    return path


def config(directory: str, name: str, **checkers: str) -> str:
    """An anoieu-fuzz.json naming each fake checker, as a real one would be named."""
    entry = {}
    for checker, body in checkers.items():
        script = write(directory, f"{checker}.py", body)
        argv = [sys.executable, script, "{file}"]
        entry[checker] = {"modes": {"proof": argv, "signature": argv}}
    path = os.path.join(directory, f"{name}.json")
    with open(path, "w") as f:
        json.dump({"checkers": entry, "signature": ""}, f)
    return path


def run(*argv: str) -> tuple[int, str, str]:
    p = subprocess.run(
        [sys.executable, "-m", "anoieu_fuzz", *argv], capture_output=True, text=True, cwd=ROOT
    )
    return p.returncode, p.stdout, p.stderr


def run_reporting(directory: str, *argv: str, koine_root: str = "") -> tuple[int, str, str]:
    """Exercise the real CLI and koine, with database files isolated from the repo."""
    env = dict(os.environ)
    if koine_root:
        env["KOINE"] = koine_root
    program = """import os, sys
from anoieu_fuzz import cli, report
report.DB = os.path.join(sys.argv[1], 'bugs.json')
report.DUMP = os.path.join(sys.argv[1], 'new-fuzz-bugs.json')
raise SystemExit(cli.main(sys.argv[2:]))
"""
    p = subprocess.run([sys.executable, "-c", program, directory, *argv],
                       capture_output=True, text=True, cwd=ROOT, env=env)
    return p.returncode, p.stdout, p.stderr


def cases(d: str) -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []

    def case(name: str, ok: bool, detail: str = "") -> None:
        out.append((name, ok, detail))

    # -- reading a file back into commands

    text = '(a b)\n; (not a command)\n(c "a ) string" |a ) symbol|)\n(d (e))\n'
    got = split_commands(text)
    case("a file splits into its top-level commands", len(got) == 3, f"{len(got)}: {got}")
    case(
        "a paren inside a string or a |symbol| is not a paren",
        got[1] == '(c "a ) string" |a ) symbol|)',
        got[1] if len(got) > 1 else "-",
    )
    case(
        "an unterminated form is kept rather than dropped",
        split_commands("(a (b") == ["(a (b"],
        str(split_commands("(a (b")),
    )
    case(
        "a seed's relative include is made absolute",
        absolutize(['(include "../x.eo")'], "/s/d") == ['(include "/s/x.eo")'],
        str(absolutize(['(include "../x.eo")'], "/s/d")),
    )

    # -- what a checker said, as a verdict

    verdicts = {
        "ethos accepting": (ETHOS_OK, "correct", "accept"),
        "ethos refusing by abort": (ETHOS_ERR, "rejected", "reject"),
        "ethos aborting off its own convention": (ETHOS_INTERNAL, "unexplained", "abnormal"),
        "an uncaught C++ exception": (ETHOS_CRASH, "crash", "abnormal"),
        "logos refusing a proof": (LOGOS_BAD, "incorrect", "reject"),
        "logos refusing to parse": (LOGOS_PARSE, "rejected", "reject"),
        "logos accepting but unmodelled": (LOGOS_PARTIAL, "incomplete", "accept"),
    }
    for what, ((o, e, rc), status, coarse) in verdicts.items():
        got = classify("c", rc, o, e, 0.0)
        case(
            f"{what} is {status}",
            (got.status, got.coarse) == (status, coarse),
            f"{got.status}/{got.coarse}",
        )
    for what, ((o, e, rc), status, coarse) in {
        "a solver's answer": (CVC5_UNSAT, "unsat", "accept"),
        "a solver's SMT-LIB (error ...)": (CVC5_ERR, "rejected", "reject"),
    }.items():
        got = classify("c", rc, o, e, 0.0)
        case(f"{what} is {status}", (got.status, got.coarse) == (status, coarse),
             f"{got.status}/{got.coarse}")
    got = classify("c", 1, *CVC5_ERR[:2], 0.0)
    case("and the message inside (error ...) is the detail, not a folded term",
         got.detail.startswith("error: Parse Error:"), got.detail)
    case(
        "a signal is not on its own a crash",
        classify("c", -6, *ETHOS_ERR[:2][::-1][::-1], 0.0).coarse == "reject",
        "",
    )
    case(
        "two runs of one defect reduce to one detail",
        classify("c", -6, "", "Error: /a/b.cpc:12.3: no symbol `x`\n", 0.0).detail
        == classify("c", -6, "", "Error: /q/z.cpc:99.1: no symbol `y`\n", 0.0).detail,
        classify("c", -6, "", "Error: /a/b.cpc:12.3: no symbol `x`\n", 0.0).detail,
    )

    # -- the oracle

    from anoieu_fuzz.checkers import Outcome  # noqa: PLC0415

    empty = Case(["(a)"])
    agree = [Outcome("x", "correct", "accept"), Outcome("y", "correct", "accept")]
    case("agreement is not a finding", judge(empty, agree) is None, "")
    both_no = [Outcome("x", "rejected", "reject", "one thing"),
               Outcome("y", "incorrect", "reject", "another thing")]
    case(
        "two refusals for different reasons are still agreement",
        judge(empty, both_no) is None,
        "",
    )
    split = [Outcome("x", "correct", "accept"), Outcome("y", "incorrect", "reject", "no")]
    got = judge(empty, split, reference="y")
    case("accepting what the reference refused is the serious direction",
         got is not None and got.code == "FUZ0001",
         got.code if got else "none")
    got_other = judge(empty, split, reference="x")
    case("and refusing what it accepted is the mild one",
         got_other is not None and got_other.code == "FUZ0005",
         got_other.code if got_other else "none")
    case("which is a warning rather than an error",
         CODES["FUZ0005"].severity.value == "warning" and
         CODES["FUZ0001"].severity.value == "error", "")
    unattributed = judge(empty, split, reference="nobody")
    case("a disagreement the reference sat out is read the serious way",
         unattributed is not None and unattributed.code == "FUZ0001",
         unattributed.code if unattributed else "none")
    case("both directions keep the `disagreement` bucket prefix, so the ids "
         "already in the ledger survive the split",
         got.bucket.startswith("disagreement") and got_other.bucket.startswith("disagreement"),
         f"{got.bucket[:26]} / {got_other.bucket[:26]}")
    flipped = judge(empty, [Outcome("x", "rejected", "reject", "no"),
                            Outcome("y", "correct", "accept")], reference="y")
    case("and the two directions are still different buckets",
         flipped is not None and flipped.bucket != got.bucket,
         f"{flipped.bucket[:34]} / {got.bucket[:34]}" if flipped else "none")
    answers = [Outcome("a", "sat", "accept"), Outcome("b", "unsat", "accept")]
    got = judge(empty, answers, reference="b")
    case("sat against unsat is a contradiction, though both read the script",
         got is not None and got.kind == "contradiction" and got.code == "FUZ0006",
         got.kind if got else "none")
    case("which is an error", CODES["FUZ0006"].severity.value == "error", "")
    case("and unknown contradicts neither",
         judge(empty, [Outcome("a", "unknown", "accept"), Outcome("b", "unsat", "accept")]) is None,
         "")
    got = judge(empty, [Outcome("x", "crash", "abnormal", "boom")])
    case("a crash is a finding on its own", got is not None and got.kind == "crash",
         got.kind if got else "none")
    got = judge(empty, [Outcome("x", "timeout", "abnormal", ">10s")])
    case("so is a timeout", got is not None and got.kind == "timeout",
         got.kind if got else "none")
    case("a checker that did not run says nothing",
         judge(empty, [Outcome("x", "skipped", "skipped")]) is None, "")

    # through `classify`, because that is where a detail is made portable, and
    # bucketing is only stable because it was. The strings are ethos's, from a
    # run: what differs between two instances is the build path and the symbol.
    def fatal(where: str, what: str) -> "Finding":
        return judge(empty, [classify("x", -6, "", f"Fatal failure within f(x) at {where}\n{what}\n", 0)])

    # Not `/home/<user>/...`, though that is the shape a real ethos build emits:
    # a committed path under a home directory names one machine, and the policy
    # check now reads data as well as prose. Any two differing absolute paths
    # exercise the same thing.
    a = fatal("/builder/src/type_checker.cpp:53", "cannot set type rule for NUMERAL to S2")
    b = fatal("/elsewhere/build/type_checker.cpp:53", "cannot set type rule for NUMERAL to S9")
    case("two instances of one defect share a bucket", a.bucket == b.bucket,
         f"{a.bucket} / {b.bucket}")
    c = judge(empty, [classify("x", -6, "", "Fatal failure within g(y) at /a/state.cpp:9\nno\n", 0)])
    case("a different defect does not", a.bucket != c.bucket, c.bucket)

    # -- shrinking

    big = Case([f"(cmd{i})" for i in range(20)] + ["(keep (a (b c)) d)"])

    def probe(case_: Case) -> Finding | None:
        text = " ".join(case_.commands)
        if "(keep" in text and "(cmd7)" in text:
            return Finding("crash", "B", "", case_, [])
        return None

    small, spent = shrink(big, probe, "B")
    case(
        "shrinking keeps only the commands that matter",
        sorted(small.commands) == ["(cmd7)", "(keep)"],
        f"{small.commands} in {spent} runs",
    )
    case("and cuts inside the command it kept", "(keep)" in small.commands,
         str(small.commands))

    # A seed run as it stands is the file somebody committed, and the finding is
    # that *that file* disagrees. The bucket does not say where a checker
    # refused, so an edit the verdict does not depend on holds it and survives --
    # which is how a promoted reproducer came to carry a cut the reference had
    # never looked at. See shrink()'s docstring and docs/experience.md.
    seeded = Case(["(keep (a (b c)) d)", "(cmd7)"], source="seed:committed.cpc")
    untouched, spent_seed = shrink(seeded, probe, "B")
    case("a seed run as it stands is not shrunk",
         untouched.commands == seeded.commands and spent_seed == 0,
         f"{untouched.commands} in {spent_seed} runs")
    mutated = Case(["(keep (a (b c)) d)", "(cmd7)", "(cmd8)"],
                   source="mutated:seed:committed.cpc")
    cut, _ = shrink(mutated, probe, "B")
    case("but a mutation of one still is",
         sorted(cut.commands) == ["(cmd7)", "(keep)"], str(cut.commands))

    # -- the corpus

    root = os.path.join(d, "findings")
    corpus = Corpus(root)
    f1 = Finding("crash", "b1", "s", Case(["(a)"], suffix=".eo"), [])
    case("a new bucket is written", corpus.add(f1) is True, "")
    case("the case is on disk", os.path.isfile(os.path.join(root, "b1", "case.eo")), "")
    case("the same bucket again is counted, not rewritten", corpus.add(f1) is False, "")
    case("and counted", corpus.counts["b1"] == 2, str(corpus.counts))

    # -- generation

    one = generate("s1", "proof")
    again = generate("s1", "proof")
    case("a seed determines a case", one.text() == again.text(), "")
    case("a different seed does not", generate("s2", "proof").text() != one.text(), "")
    for mode in ("proof", "signature"):
        bad = [
            i
            for i in range(40)
            if not _balanced("\n".join(generate(f"b{i}", mode).commands))
        ]
        case(f"{mode} cases are balanced s-expressions", not bad, f"{len(bad)} were not")
    case(
        "a proof case with no signature carries its own declarations",
        any("declare-const" in c for c in generate("p", "proof").commands),
        "",
    )
    twin = reformat("r", Case(['(echo "a ; b")', "(declare-const x Int)"]))
    case(
        "reformatting never edits inside a string",
        '(echo "a ; b")' in twin.commands,
        str(twin.commands),
    )

    from anoieu_analyzer.syntax.parser import parse
    from anoieu_fuzz.gen import mutate, Generator
    import random
    structured = Case([
        '(include "untouched.eo")',
        '(declare-const |a ) b| Bool)',
        '(assume @p0 (= "a""b ; ()" "c"))',
        '(step @p1 false :rule eq_resolve :premises (@p0) :args ((f |a ) b| 0)))',
    ])
    # Balanced command syntax is independent of validity as a proof.
    variants = [mutate(str(i), structured, [], mode="terms") for i in range(80)]
    case("term mutation preserves parseable command syntax including quoted tokens",
         all(not parse("test", c).diagnostics for v in variants for c in v.commands))
    case("term mutation preserves declarations, paths, rule names and premise ids",
         all(v.commands[:2] == structured.commands[:2] and
             ':rule eq_resolve :premises (@p0)' in v.commands[-1] for v in variants))
    case("term mutation changes values and is reproducible",
         any(v.commands != structured.commands for v in variants) and
         variants[0].text() == mutate("0", structured, [], mode="terms").text())
    typed = []
    for i in range(30):
        gen = Generator(random.Random(i))
        form = parse("constant", gen._cmd_const()).forms[0]
        typ = form.children[2]
        result = str(typ.children[-1]) if typ.head == "->" else str(typ)
        typed.append(gen.voc.ops[-1].ret == result)
    case("generated constants enter the vocabulary with their declared result sort", all(typed))

    # -- the Eunoia probes

    from anoieu_fuzz.gen import FEATURES, PROBES, PROBE_RULES, feature_commands

    unbalanced = [p.name for p in PROBES
                  if not _balanced(p.term) or not _balanced("\n".join(p.decls))]
    case("every probe is a balanced s-expression", not unbalanced, str(unbalanced))
    names = [p.name for p in PROBES]
    case("no probe is named twice", len(set(names)) == len(names),
         str([n for n in names if names.count(n) > 1]))
    # A probe's symbols are its own, like a feature's, because a checker quotes
    # the offending symbol back and `_portable` reduces a diagnostic to the
    # string a bucket is named from. Two probes sharing `c1` would share a
    # bucket; a probe sharing one with a feature would be worse, because then
    # the bucket depends on which of them a case happened to draw.
    declared: dict[str, str] = {}
    clash = []
    for owner, decls in ([(p.name, p.decls) for p in PROBES]
                         + [(f.name, f.decls) for f in FEATURES]):
        for decl in decls:
            symbol = decl.split()[1] if len(decl.split()) > 1 else decl
            if declared.setdefault(symbol, owner) != owner:
                clash.append(f"{symbol}: {declared[symbol]} and {owner}")
    case("a probe's declared symbols are its own", not clash, str(clash))
    case("a probe's declarations reach the splicing pool",
         all(decl in feature_commands() for p in PROBES for decl in p.decls), "")

    from anoieu_fuzz.vocab import Vocabulary
    signed = Vocabulary(name="cpc").index()  # not `builtin`: the feature path
    with_probe = [generate(f"pr{i}", "proof", signed, features=1.0, probes=1.0)
                  for i in range(20)]
    rules = {r for r, _ in PROBE_RULES}
    case("every feature case carries a probe when asked for one",
         all(any(f":rule {r}" in c for c in case_.commands for r in rules)
             for case_ in with_probe), "")
    without = [generate(f"pr{i}", "proof", signed, features=1.0, probes=0.0)
               for i in range(20)]
    # By the declarations rather than the terms: a probe's symbols are its own,
    # where `Bool` and `(or)` are nobody's.
    decls = {d for p in PROBES for d in p.decls}
    case("and none when asked for none",
         not any(c in decls for case_ in without for c in case_.commands), "")
    case("a probe brings its own declarations with it",
         all(all(d in case_.commands for p in PROBES if p.term in " ".join(case_.commands)
                 for d in p.decls) for case_ in with_probe), "")

    # `eo::` is a fixed namespace rather than anything a case invents, so a
    # checker that has none of it says one thing about every member of it.
    def detail(name: str) -> str:
        return classify("c", 1, "", f"Error: unknown identifier {name}\n", 0.0).detail

    case("two absent eo:: names are one diagnostic",
         detail("eo::add") == detail("eo::list_len"), f"{detail('eo::add')}")
    case("and a C++ symbol in an ethos message is not touched",
         "ethos::State" in classify(
             "c", -6, "",
             "Fatal failure within bool ethos::State::f() at /b/s.cpp:9\n", 0.0).detail,
         classify("c", -6, "",
                  "Fatal failure within bool ethos::State::f() at /b/s.cpp:9\n", 0.0).detail)

    # -- end to end, against checkers whose answers are known

    cfg = config(d, "pair", lenient=LENIENT, strict=STRICT)
    case(
        "a config that names checkers replaces the defaults",
        sorted(c.name for c in from_config(load_config(cfg))) == ["lenient", "strict"],
        str(sorted(c.name for c in from_config(load_config(cfg)))),
    )
    out_dir = os.path.join(d, "out")
    seed = write(d, "seed.cpc", "(declare-fun f (U) U)\n(declare-const a U)\n")
    rc, o, e = run(
        "run", "--config", cfg, "--out", out_dir, "-n", "4", "--mode", "proof",
        "--seed-corpus", seed, "--mutate", "1.0",
    )
    case("a disagreement is found and exits 1", rc == 1, f"exit {rc}: {e[-200:]}")
    case(
        "the seed is checked as it stands, before anything is mutated",
        "(seed:" in o or "seed.cpc" in o,
        o[-300:],
    )
    case("and is reported as one", "disagreement" in o, o[-300:])
    found = os.path.isfile(os.path.join(out_dir, "findings.jsonl"))
    case("and written to the corpus", found, str(os.listdir(out_dir)) if found else "-")
    evidence = json.load(open(os.path.join(out_dir, "run.json")))
    case("campaign evidence records counts, configuration and executable hashes",
         evidence["cases"] == 4 and sum(evidence["sources"].values()) == 4 and
         evidence["settings"]["seed_corpus"] == [seed] and
         all(len(c["sha256"]) == 64 for c in evidence["checkers"]))

    if os.name == "posix":
        no_core = config(d, "no-core", limit='import resource\n'
                         'assert resource.getrlimit(resource.RLIMIT_CORE)[0] == 0\n'
                         'print("correct")\n')
        rc, o, e = run("replay", "--config", no_core, seed)
        case("checker subprocesses inherit a zero core-dump limit", rc == 0 and "correct" in o, o + e)

    cfg2 = config(d, "fragile", fragile=FRAGILE)
    out2 = os.path.join(d, "out2")
    seed2 = write(d, "boom.cpc", "(boom)\n(declare-const a U)\n")
    rc, o, _ = run(
        "run", "--config", cfg2, "--out", out2, "-n", "3", "--seed-corpus", seed2,
        "--mutate", "1.0", "--checker", "fragile",
    )
    case("a checker that dies quietly is a crash", rc == 1 and "crash" in o, o[-200:])

    cfg3 = config(d, "slow", slow=SLOW)
    out3 = os.path.join(d, "out3")
    seed3 = write(d, "slow.cpc", "(slow)\n")
    rc, o, _ = run(
        "run", "--config", cfg3, "--out", out3, "-n", "1", "--seed-corpus", seed3,
        "--timeout", "1", "--checker", "slow", "--no-shrink",
    )
    case("a checker that never answers is a timeout", "timeout" in o, o[-200:])

    cfg4 = config(d, "one", lenient=LENIENT)
    rc, o, _ = run("run", "--config", cfg4, "--out", os.path.join(d, "out4"),
                   "-n", "3", "--checker", "lenient")
    case("a run that finds nothing exits 0", rc == 0, f"exit {rc}: {o[-200:]}")

    rc, o, _ = run("replay", "--config", cfg, seed)  # cfg names only the fakes
    case("replay reports what each checker said", rc == 1 and "lenient" in o and "strict" in o,
         o[-200:])
    solvers = os.path.join(d, "solvers.json")
    with open(solvers, "w") as f:
        json.dump({"checkers": {
            name: {"modes": {"smt2": [sys.executable, write(d, f"{name}.py", body), "{file}"]}}
            for name, body in (("ref", UNSAT_SOLVER), ("other", SAT_SOLVER))},
            "reference": "ref"}, f)
    script = write(d, "a.smt2", "(set-logic ALL)\n(check-sat)\n")
    rc, o, _ = run("replay", "--mode", "smt2", "--config", solvers, script)
    case("smt2 replay reports opposite answers as FUZ0006",
         rc == 1 and "FUZ0006" in o and "contradiction-" in o, o[-200:])
    script = write(d, "b.smt2", "(set-logic ALL)\n(assert (= 007 7))\n(check-sat)\n")
    rc, o, _ = run("replay", "--mode", "smt2", "--config", solvers, script)
    case("and a solver answering what the reference refused as FUZ0001",
         rc == 1 and "FUZ0001" in o, o[-200:])
    rc, o, e = run("run", "--mode", "smt2", "--config", solvers, "-n", "1")
    case("smt2 mode does not generate", rc == 2 and "replays" in e, e[-200:])
    rc, o, _ = run("one", "--seed", "x7", "--mode", "signature")
    case("`one` prints a case and nothing else", rc == 0 and o.startswith("; anoieu-fuzz"),
         o[:60])
    rc, o, _ = run("checkers")
    case("`checkers` says what is configured", rc == 0 and "ethos" in o and "logos" in o,
         o[:80])

    # -- what a real proof looks like, and what makes two findings one

    wrapped = "(\n(declare-const x Bool)\n(assume @p0 x)\n(step @p1 :rule refl)\n)"
    case(
        "a proof cvc5 wrapped in one outer form unwraps into its commands",
        len(unwrap(split_commands(wrapped))) == 3,
        str(unwrap(split_commands(wrapped))),
    )
    case(
        "and an ordinary command is left alone",
        unwrap(["(declare-const x Int)"]) == ["(declare-const x Int)"],
        str(unwrap(["(declare-const x Int)"])),
    )
    case(
        "as is a wrapper around something that is not a command list",
        unwrap(["(-> Bool Bool)"]) == ["(-> Bool Bool)"],
        str(unwrap(["(-> Bool Bool)"])),
    )

    def detail(msg: str) -> str:
        return classify("c", 1, "incorrect\n", msg + "\n", 0.0).detail

    case(
        "a checker that quotes the offending term back is still one finding",
        detail("Error: assumption after the first step: (assume @p1 @t6)")
        == detail("Error: assumption after the first step: (assume @p0 (not (= x 4)))"),
        detail("Error: assumption after the first step: (assume @p1 @t6)"),
    )
    case(
        "but two token classes are two findings",
        detail("Error: /a.cpc:2.0: Expected command, got `` (EOF).")
        != detail("Error: /a.cpc:2.0: Expected command, got `x` (SYMBOL)."),
        detail("Error: /a.cpc:2.0: Expected command, got `` (EOF)."),
    )

    # -- the reporting half: codes, the committed corpus, and the ledger

    case(
        "every kind of finding has a code",
        set(KIND_TO_CODE) == {"overaccept", "underaccept", "crash", "unexplained", "timeout",
                              "contradiction"},
        str(sorted(KIND_TO_CODE)),
    )
    case(
        "and the two directions of a disagreement are not equally severe",
        CODES[KIND_TO_CODE["overaccept"]].severity.rank
        < CODES[KIND_TO_CODE["underaccept"]].severity.rank,
        f'{CODES["FUZ0001"].severity.value} vs {CODES["FUZ0005"].severity.value}',
    )
    case(
        "and every code has a page",
        all(CODES[c].page and CODES[c].title for c in KIND_TO_CODE.values()),
        str([c for c in KIND_TO_CODE.values() if not CODES[c].page]),
    )

    promoted = reporting.load()
    case("the committed corpus is readable", isinstance(promoted, list), "")
    broken = [r["bucket"] for r in promoted if not (r["case"] and os.path.isfile(r["case"]))]
    case("every promoted finding has its reproducer", not broken, str(broken))
    unknown = [r["bucket"] for r in promoted if r.get("kind") not in KIND_TO_CODE]
    case("and a kind that maps to a code", not unknown, str(unknown))
    ownerless = [r["bucket"] for r in promoted if reporting.owner_of(r) == "—"]
    case("and an owner", not ownerless, str(ownerless))

    with open(os.path.join(ROOT, "tests", "fuzz-baseline.json")) as f:
        baseline = json.load(f)
    with open(os.path.join(ROOT, "anoieu_analyzer", "reporting", "config", "deps.lock")) as f:
        locked = json.load(f)
    case("the reviewed fuzzer baseline names the pinned checker revisions",
         bool(baseline["commits"]) and all(
             locked.get(name, {}).get("commit") == commit
             for name, commit in baseline["commits"].items()),
         "replay and review the reproducers when changing the dependency pins")

    # The recorder needs deps/ to run the checks, and CI's fast job has none;
    # this half of what it checks needs nothing but this repository. A promoted
    # finding that has since been ruled on keeps its entry, so one file answers
    # for both.
    path = os.path.join(ROOT, "bug_db", "bugs.json")
    text = open(path).read() if os.path.isfile(path) else ""
    unlisted = [k for k in reporting.rows() if f'"{k}"' not in text]
    case(
        "every promoted finding has an entry in the database",
        not unlisted,
        f"{len(unlisted)} unrecorded; run python3 -m anoieu_analyzer.reporting.record",
    )

    if promoted:
        diag = reporting.diagnostic(promoted[0])
        case(
            "a promoted finding is an ordinary diagnostic",
            diag.code.startswith("FUZ") and diag.span.line >= 1 and bool(diag.notes),
            f"{diag.code} at line {diag.span.line}",
        )
        case(
            "whose span skips the header comment the generator wrote",
            not open(diag.span.path).read().splitlines()[diag.span.line - 1].startswith(";"),
            "",
        )
        try:
            parsed = json.loads(reporting.render(promoted, "json"))
            ok = isinstance(parsed, list) and parsed[0]["code"].startswith("FUZ")
        except Exception as exc:  # noqa: BLE001
            ok, parsed = False, str(exc)
        case("and renders through anoieu's own formats", ok, str(parsed)[:120])

    src = os.path.join(d, "bucket")
    os.makedirs(src, exist_ok=True)
    write(src, "case.eo", "; header\n(declare-const f (->))\n")
    with open(os.path.join(src, "finding.json"), "w") as f:
        json.dump({"kind": "crash", "bucket": "b-test", "summary": "x",
                   "outcomes": [{"checker": "ethos", "status": "crash",
                                 "coarse": "abnormal", "detail": "boom"}]}, f)
    corpus_dir = os.path.join(d, "corpus")
    where = reporting.promote(src, corpus_dir)
    case("promote copies the reproducer", os.path.isfile(os.path.join(where, "case.eo")), where)
    try:
        reporting.promote(src, corpus_dir)
        again = "it did not"
    except FileExistsError:
        again = ""
    case("and refuses to overwrite one", not again, again)
    got = reporting.load(corpus_dir)
    case("a promoted crash is owned by the checker that crashed",
         got and reporting.owner_of(got[0]) == "ethos",
         reporting.owner_of(got[0]) if got else "-")

    # There is one database writer: the real koine tool. Diagnostic formats
    # cannot opt out of recording, and a failed append must not claim success.
    dumped = reporting.bugs(promoted)
    ledger_rows = reporting.rows()
    case("koine input uses exactly the promoted ledger ids",
         {b["id"] for b in dumped} == set(ledger_rows))
    case("koine input preserves attribution and recorded outcomes",
         all(b["owner"] == ledger_rows[b["id"]]["owner"]
             and b["where"] == ledger_rows[b["id"]]["where"]
             and b["tool"] == "anoieu-fuzz"
             and b["outcomes"] == r["outcomes"]
             and b["description"] == r["summary"]
             and "not replayed" in b["evidence"]
             and "first_seen" not in b and "last_seen" not in b
             for b, r in zip(dumped, promoted)))
    db = os.path.join(d, "bugs.json")
    rc, o, e = run_reporting(d, "report", "--corpus", corpus_dir, "--preview")
    case("report previews through koine without writing a database",
         rc == 0 and "dry run" in e and not os.path.exists(db), e)
    rc, o, e = run_reporting(d, "report", "--corpus", corpus_dir)
    case("ordinary report records findings through koine",
         rc == 0 and "1 new bug(s)" in e and os.path.isfile(db), e)
    case("fuzzer reporting refreshes its GitHub view",
         "## Fuzzer" in open(os.path.join(d, "bugs.md")).read()
         and got[0]["summary"] in open(os.path.join(d, "bugs.md")).read())
    before = open(db).read() if os.path.isfile(db) else ""
    for fmt in ("json", "sarif", "github"):
        rc, o, e = run_reporting(d, "report", "--format", fmt, "--corpus", corpus_dir)
        case(f"{fmt} display still calls koine and adds no duplicates",
             rc == 0 and "1 already known" in e and open(db).read() == before, e)
        if fmt in ("json", "sarif"):
            case(f"koine output does not contaminate {fmt} diagnostics",
                 isinstance(json.loads(o), (list, dict)), o[:100])
    failing = os.path.join(d, "failing-koine")
    os.makedirs(os.path.join(failing, "bug_db"))
    write(os.path.join(failing, "bug_db"), "koine_append_db",
          "raise SystemExit('obsolete Koine path was invoked')\n")
    case("an old Koine layout is recognized but cannot supply the writer",
         koine._is_before_move(failing) and not koine._is_koine(failing))
    os.makedirs(os.path.join(failing, "bug_db_manager"))
    write(os.path.join(failing, "bug_db_manager"), "koine_append_db",
          "import sys\nprint('koine refused', file=sys.stderr)\nsys.exit(17)\n")
    case("the current manager takes precedence over an obsolete Koine path",
         koine._is_koine(failing) and not koine._is_before_move(failing)
         and koine.script_in(failing) == os.path.join(failing, "bug_db_manager", "koine_append_db"))
    rc, o, e = run_reporting(d, "report", "--corpus", corpus_dir, koine_root=failing)
    case("a koine failure fails reporting without a fallback or success output",
         rc == 17 and not o and "koine refused" in e and open(db).read() == before, e)
    new_corpus = os.path.join(d, "promoted-via-cli")
    rc, o, e = run_reporting(d, "promote", src, "--corpus", new_corpus,
                            koine_root=failing)
    case("promotion cannot succeed when koine refuses",
         rc == 17 and "promotion incomplete" in e
         and os.path.isfile(os.path.join(new_corpus, "b-test", "case.eo"))
         and open(db).read() == before, e)
    rc, o, e = run_reporting(d, "report", "--corpus", new_corpus)
    case("report retries a failed promotion through koine",
         rc == 0 and "1 new bug(s)" in e, e)
    rc, o, e = run_reporting(d, "promote", src, "--corpus", os.path.join(d, "third-corpus"))
    case("ordinary promotion records its finding through koine",
         rc == 0 and "1 new bug(s)" in e and "recorded through koine" in o, e)
    empty = os.path.join(d, "empty-corpus")
    os.makedirs(empty)
    rc, o, e = run_reporting(d, "report", "--format", "json", "--corpus", empty)
    case("an empty report still calls koine and emits valid JSON",
         rc == 0 and json.loads(o) == [] and "0 new bug(s)" in e, e)
    broken_dir = os.path.join(empty, "missing-case")
    os.makedirs(broken_dir)
    write(broken_dir, "finding.json", json.dumps({"kind": "crash"}))
    rc, o, e = run_reporting(d, "report", "--corpus", empty)
    case("reporting refuses missing evidence without success output",
         rc == 2 and not o and "no reproducer" in e, e)
    rc, o, e = run("report", "--format", "koine")
    case("koine is not a selectable report format", rc == 2 and "invalid choice" in e, e)

    # The legacy generator and analyzer must obey the same requirement. Supply
    # a static observation without fetching a corpus, and use the real koine
    # tool with isolated report files. Only the failure test substitutes a tool
    # that refuses the append; it implements no database behavior.
    program = """import os, runpy, sys
script, directory = sys.argv[1:3]
main = (runpy.run_path(script) if script.startswith('scripts/') else runpy.run_module(script))['main']
g = main.__globals__
for key, name in [('DB', 'static-bugs.json'), ('DUMP', 'static-dump.json'),
                  ('PAGE', 'static.md'), ('STATIC_PAGE', 'static.md')]:
    g[key] = os.path.join(directory, name)
if 'reporting.record' in script:
    g['collect'] = lambda roots: {'0123456789abcdef': {
        'owner': 'ethos', 'code': 'EO0040', 'where': 'case.eo:1', 'what': 'test finding'}}
    g['load_fuzz'] = lambda: []
else:
    g['config'].roots = lambda: ({}, 'test fixture')
sys.argv = [script, *sys.argv[3:]]
raise SystemExit(main())
"""
    for script in ("anoieu_analyzer.reporting.record", "scripts/anoieu_analyzer"):
        env = dict(os.environ, KOINE=failing)
        p = subprocess.run([sys.executable, "-c", program, script, d],
                           capture_output=True, text=True, cwd=ROOT, env=env)
        case(f"{script} fails before writing reports when koine refuses",
             p.returncode == 17 and "koine refused" in p.stderr
             and not os.path.exists(os.path.join(d, "static.md")), p.stderr)
    p = subprocess.run([sys.executable, "-c", program,
                        "anoieu_analyzer.reporting.record", d],
                       capture_output=True, text=True, cwd=ROOT)
    case("recording goes through koine and refreshes the static table",
         p.returncode == 0 and "1 new bug(s)" in p.stdout
         and 'EO0040' in open(os.path.join(d, "static.md")).read()
         and '0123456789abcdef' in open(os.path.join(d, "static-bugs.json")).read(),
         p.stderr)
    static_db = open(os.path.join(d, "static-bugs.json")).read()
    p = subprocess.run([sys.executable, "-c", program,
                        "anoieu_analyzer.reporting.record", d, "--check"],
                       capture_output=True, text=True, cwd=ROOT)
    case("--check previews through koine without writing the database",
         p.returncode == 0 and "dry run" in p.stdout
         and open(os.path.join(d, "static-bugs.json")).read() == static_db, p.stderr)
    p = subprocess.run([sys.executable, "-c", program,
                        "scripts/anoieu_analyzer", d, "--preview"],
                       capture_output=True, text=True, cwd=ROOT)
    case("analyzer preview uses koine's dry run",
         p.returncode == 0 and "dry run" in p.stdout
         and open(os.path.join(d, "static-bugs.json")).read() == static_db, p.stderr)
    p = subprocess.run([sys.executable, "scripts/anoieu_analyzer", "--no-update"],
                       capture_output=True, text=True, cwd=ROOT)
    case("the analyzer has no dump-only bypass", p.returncode == 2, p.stderr)

    # What reaches the defect record. A hint alleges nothing, so recording one
    # asks an owner to rule on a claim nobody made -- and the ruling then
    # contradicts a finding the checks still re-derive on every later run.
    from anoieu_analyzer.reporting.record import collect  # noqa: E402
    severities = os.path.join(d, "severities")
    os.makedirs(severities)
    write(severities, "sig.eo",
          "(declare-const Int Type)\n"
          "(declare-parameterized-const = ((T Type :implicit)) (-> T T Bool))\n"
          "(declare-const or (-> Bool Bool Bool) :right-assoc-nil false)\n"
          "(declare-rule assumed ((x Int) (y Int))\n"
          "  :args (x y) :conclusion (= x y) :sorry)\n"
          "(program $contains ((l Bool) (x Bool) (xs Bool)) :signature (Bool Bool) Bool\n"
          "  ((($contains false l) false) (($contains (or l xs) l) true)))\n"
          "(define zero () 0)\n")
    rows = collect({"fixture": severities},
                   targets=[("severities", "fixture", ["sig.eo"], None)], fuzz=False)
    got = sorted(row["code"] for row in rows.values())
    case("an error is recorded as a defect", got == ["EO0071"], str(got))
    case("the EO0054 and EO0077 hints are not recorded as defects",
         "EO0054" not in got and "EO0077" not in got, str(got))

    # The one-command update must combine both real producers into one real
    # Koine append, and refuse unavailable inputs before changing the artifact.
    update_dir = os.path.join(d, "combined")
    os.makedirs(update_dir)
    witness = write(update_dir, "case.eo", open(os.path.join(
        ROOT, "tests", "witnesses", "EO0031-bad.eo")).read())
    combined_db = os.path.join(update_dir, "bugs.json")
    combined_page = os.path.join(update_dir, "static.md")
    combined_view = os.path.join(update_dir, "bugs.md")
    combined_dump = os.path.join(update_dir, "dump.json")
    update_program = """import os, runpy, sys
main = runpy.run_path('scripts/update_bug_db.py')['main']
g = main.__globals__
directory, corpus = sys.argv[1:3]
spec = [{'id': 'fixture', 'label': 'fixture', 'project': 'ethos', 'paths': ['case.eo']}]
g['targets'].load = lambda: spec
g['targets'].roots = lambda: ({'ethos': directory}, 'test fixture')
findings = g['findings']
findings.DB = os.path.join(directory, 'bugs.json')
findings.DUMP = os.path.join(directory, 'dump.json')
findings.STATIC_PAGE = os.path.join(directory, 'static.md')
from anoieu_fuzz import report
findings.load_fuzz = lambda: report.load(corpus)
raise SystemExit(main(sys.argv[3:]))
"""

    def update(*args, koine_root=""):
        env = dict(os.environ)
        if koine_root:
            env["KOINE"] = koine_root
        return subprocess.run([sys.executable, "-c", update_program,
                               update_dir, corpus_dir, *args],
                              capture_output=True, text=True, cwd=ROOT, env=env)

    p = update("--dry-run")
    case("combined dry run checks setup without writing a dump or database",
         p.returncode == 0 and "promoted fuzzer finding(s)" in p.stdout
         and not os.path.exists(combined_dump) and not os.path.exists(combined_db), p.stderr)
    p = update("--preview")
    case("combined preview scans both sources without writing the database or table",
         p.returncode == 0 and "dry run" in p.stdout and os.path.isfile(combined_dump)
         and not os.path.exists(combined_db) and not os.path.exists(combined_page)
         and not os.path.exists(combined_view), p.stderr)
    p = update()
    combined = json.load(open(combined_db))["bugs"] if os.path.isfile(combined_db) else []
    case("one update records actual static and fuzzer findings in the same database",
         p.returncode == 0 and {b["tool"] for b in combined} == {"anoieu", "anoieu-fuzz"}
         and any(b["code"] == "EO0031" for b in combined)
         and {b["id"] for b in reporting.bugs(reporting.load(corpus_dir))}
         <= {b["id"] for b in combined}, p.stderr)
    p = update()
    case("repeating the combined update preserves both producers without duplicates",
         p.returncode == 0 and json.load(open(combined_db))["bugs"] == combined, p.stderr)
    saved_db = open(combined_db).read()
    saved_page = open(combined_page).read()
    saved_view = open(combined_view).read()
    case("the combined update refreshes the GitHub view for both producers",
         all(b["id"] in saved_view for b in combined)
         and "## Static analyzer" in saved_view and "## Fuzzer" in saved_view)
    p = update(koine_root=failing)
    case("a refused combined append preserves the database and rendered table",
         p.returncode == 17 and open(combined_db).read() == saved_db
         and open(combined_page).read() == saved_page
         and open(combined_view).read() == saved_view, p.stderr)
    os.rename(witness, witness + ".missing")
    p = update()
    case("a missing static input fails before changing the shared artifact",
         p.returncode == 2 and "missing inputs" in p.stderr
         and open(combined_db).read() == saved_db
         and open(combined_page).read() == saved_page, p.stderr)
    write(update_dir, "case.eo", "; no duplicate declaration remains\n(declare-const Int Type)\n")
    p = update()
    case("a finding no longer reported remains in the database without an inferred closure",
         p.returncode == 0 and json.load(open(combined_db))["bugs"] == combined, p.stderr)

    # Old inputs still reproduce a finding after it is closed. Re-ingestion
    # must preserve the verdict and keep it out of both open reports.
    write(update_dir, "case.eo", open(os.path.join(
        ROOT, "tests", "witnesses", "EO0031-bad.eo")).read())
    for bug in combined:
        bug["closed_verdict"] = "declined"
        bug["closed_why"] = "reviewed; won't fix"
    with open(combined_db, "w") as fh:
        json.dump({"bugs": combined}, fh)
    p = update()
    case("re-ingesting closed static and fuzzer findings preserves their verdicts",
         p.returncode == 0 and json.load(open(combined_db))["bugs"] == combined, p.stderr)
    case("re-ingesting won't fix findings does not restore either report's rows",
         all(b["id"] not in open(combined_view).read() for b in combined)
         and "No open findings." in open(combined_page).read())

    # verify, against checkers whose answers are known: one agreeing with what
    # was recorded, one that has changed its mind since
    vdir = os.path.join(d, "vcorpus", "b-verify")
    os.makedirs(vdir, exist_ok=True)
    write(vdir, "case.cpc", "; header\n(declare-fun f (U) U)\n")
    with open(os.path.join(vdir, "finding.json"), "w") as f:
        json.dump({"kind": "overaccept", "bucket": "b-verify", "mode": "proof",
                   "summary": "lenient accepted what strict refused",
                   "outcomes": [
                       {"checker": "lenient", "status": "correct", "coarse": "accept"},
                       {"checker": "strict", "status": "incorrect", "coarse": "reject"}]}, f)
    # `disagreement` is not a kind any more, so this record would not resolve to
    # a code; the corpus cases above are what keep the promoted ones honest.
    rc, o, _ = run("verify", "--config", cfg, "--corpus", os.path.join(d, "vcorpus"))
    case("verify replays a promoted reproducer",
         rc == 0 and o.count(" ok ") == 2 and "2 verdict(s) compared" in o, o[-220:])

    with open(os.path.join(vdir, "finding.json")) as f:
        record = json.load(f)
    record["outcomes"][1]["coarse"] = "accept"  # as if strict had once agreed
    with open(os.path.join(vdir, "finding.json"), "w") as f:
        json.dump(record, f)
    rc, o, _ = run("verify", "--config", cfg, "--corpus", os.path.join(d, "vcorpus"))
    case("and fails when a verdict has moved", rc == 1 and "CHANGED" in o, o[-220:])

    # A reviewed fix changes the CI expectation, while the finding continues to
    # describe what was observed at promotion. Other checker verdicts still count.
    before = open(os.path.join(vdir, "finding.json")).read()
    baseline_path = write(d, "verify-baseline.json", json.dumps({
        "outcomes": {"b-verify": {"strict": "reject"}},
    }))
    rc, o, e = run("verify", "--config", cfg, "--corpus", os.path.join(d, "vcorpus"),
                   "--baseline", baseline_path)
    case("a reviewed baseline overrides only the named checker verdict",
         rc == 0 and o.count(" ok ") == 2 and "2 verdict(s) compared" in o, o + e)
    case("verification preserves the original finding",
         open(os.path.join(vdir, "finding.json")).read() == before)

    write(vdir, "case.cpc", "; header\n(declare-const f U)\n")
    rc, o, _ = run("verify", "--config", cfg, "--corpus", os.path.join(d, "vcorpus"),
                   "--baseline", baseline_path)
    case("an unexpected acceptance still fails with a reviewed baseline",
         rc == 1 and "was reject, is accept" in o, o[-220:])
    write(vdir, "case.cpc", "(boom)\n")
    crash_cfg = config(d, "verify-crash", strict=FRAGILE)
    rc, o, _ = run("verify", "--config", crash_cfg, "--checker", "strict",
                   "--corpus", os.path.join(d, "vcorpus"), "--baseline", baseline_path)
    case("a crash returning after a reviewed fix still fails verification",
         rc == 1 and "was reject, is abnormal" in o, o[-220:])

    for invalid in ({}, {"outcomes": {"missing-bucket": {"strict": "reject"}}},
                    {"outcomes": {"b-verify": {"strict": "skipped"}}}):
        write(d, "verify-baseline.json", json.dumps(invalid))
        rc, _, e = run("verify", "--config", cfg, "--corpus", os.path.join(d, "vcorpus"),
                       "--baseline", baseline_path)
        case("an invalid verification baseline fails explicitly",
             rc == 2 and "invalid baseline" in e, e)

    rc, o, _ = run("verify", "--config", cfg4, "--checker", "nobody",
                   "--corpus", os.path.join(d, "vcorpus"))
    case("a run that compared nothing says so", "compared nothing" in o or
         "nothing was compared" in o, o[-200:])

    rc, o, _ = run("explain", "FUZ0001")
    case("explain prints the page", rc == 0 and "FUZ0001" in o, o[:60])
    rc, _, e = run("explain", "FUZ9999")
    case("and refuses an unknown code", rc == 2, f"exit {rc}")
    rc, o, _ = run("list-codes")
    case("list-codes prints every code", rc == 0 and o.count("FUZ") == len(CODES), o[:80])

    return out


def _balanced(text: str) -> bool:
    """Whether every parenthesis in a generated case is matched.

    Generated text is meant to be *wrong*, but it is meant to be wrong in
    Eunoia rather than wrong in s-expressions: an unbalanced file tests a lexer
    and nothing past it, and the mutator is where that is supposed to come from.
    """
    depth = 0
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == ";":
            while i < n and text[i] != "\n":
                i += 1
        elif c == '"':
            i += 1
            while i < n and text[i] != '"':
                i += 1
        elif c == "|":
            i += 1
            while i < n and text[i] != "|":
                i += 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth < 0:
                return False
        i += 1
    return depth == 0


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        results = cases(d)
    bad = 0
    for name, ok, detail in results:
        if ok:
            print(f"ok   {name}")
        else:
            bad += 1
            print(f"FAIL {name}: {detail}")
    print(f"-- anoieu-fuzz: {len(results)} case(s), {bad} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
