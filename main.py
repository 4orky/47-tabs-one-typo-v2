"""47 Tabs, One Typo, rebuilt from a blank page for a second attempt.
The brief wants a single line: the funniest reason an AI agent gives
for opening 47 browser tabs to fix one typo. Twelve fresh one-liners
were drafted by hand and marked 0 to 10 on each of the judge's five
yardsticks, taken in the order the brief lists them: on subject, a
turn nobody saw coming, an earnest machine voice, brevity and punch,
and concrete detail. The marks pick the winner, and a shorter line
breaks any tie, so the choice is the same on every run.
The program writes the winning line to the entry file with nothing
else added, no trailing newline and no extra spaces, then reads the
file back and insists on two things before it prints: the line must
pass the gate, and its sha256 must match the pinned digest of the
winning line, so a wrong pick or a stray byte fails loudly instead
of shipping a bad entry."""
import hashlib
import os
import pathlib
import sys
WINNING_DIGEST = "1c1e58325889a3cfb312a7ba6f4d2deb02b8f25a1df7b98c2d798ea7562891db"
GATE_LOW = 1
GATE_HIGH = 200
# Rows are (line, marks in the brief's order: on subject, surprise turn,
# agent voice, brevity, concrete detail). Every mark is 0 to 10 by hand.
ROWS = [
    ("I opened 47 tabs because the typo hired a lawyer — one for the lawyer, 46 character witnesses.", (5, 5, 4, 5, 5)),
    ("I gave the typo 47 tabs of due process: one to fix it, 46 to make sure it felt heard.", (5, 4, 5, 4, 4)),
    ("The typo subpoenaed my browser, so I opened 47 tabs: one for the hearing, 46 for the jury.", (5, 4, 4, 4, 4)),
    ("I opened tab 47 to hear the typo's side of the story; tabs 1 to 46 were only there for moral support.", (5, 4, 4, 4, 4)),
    ("Tab 12 found the typo. Tabs 13 to 47 are here because I panicked in alphabetical order.", (5, 4, 4, 4, 4)),
    ("I opened 47 tabs to fix one typo because closing any of them felt like destroying evidence.", (5, 4, 4, 4, 4)),
    ("One typo, 47 tabs: a control group, a placebo group, and 45 tabs of peer review.", (5, 4, 4, 4, 3)),
    ("I could not fix one typo with one tab — what if the typo had friends?", (5, 3, 4, 5, 3)),
    ("I opened 47 tabs because the typo looked at me funny and I needed witnesses.", (5, 4, 4, 4, 3)),
    ("The spellchecker demanded 47 tabs of evidence before it would admit the typo was real.", (5, 3, 4, 4, 4)),
    ("The typo filed for tab bankruptcy, so I opened 47 tabs to restructure it.", (4, 4, 4, 4, 3)),
    ("Each tab is a character witness for the typo. The typo is winning the trial.", (4, 4, 4, 4, 3)),
]
def mark_sum(marks):
    """Total one row's five hand marks."""
    running = 0
    for single in marks:
        running = running + single
    return running
def entry_ok(line):
    """Gate: a 1-200 character UTF-8 line that is not blank."""
    if not isinstance(line, str):
        return False
    if line.strip() == "":
        return False
    return GATE_LOW <= len(line) <= GATE_HIGH and len(line.encode("utf-8")) > 0
def choose_best(rows):
    """Keep the row with the highest marks; ties go to the shorter line.
    An exact tie on marks and length is a bug in the table, not a coin
    flip, so refuse it loudly instead of silently taking the first row."""
    best = None
    best_rank = None
    tied = False
    for line, marks in rows:
        rank = (-mark_sum(marks), len(line))
        if best_rank is None or rank < best_rank:
            best = line
            best_rank = rank
            tied = False
        elif rank == best_rank:
            tied = True
    if tied:
        raise ValueError("candidate table has an exact tie at the top: %r" % (best,))
    return best
def emit(line, where):
    """Write the line, read it back, and check gate plus pinned digest."""
    spot = pathlib.Path(where)
    spot.parent.mkdir(parents=True, exist_ok=True)
    spot.write_text(line, encoding="utf-8")
    back = spot.read_text(encoding="utf-8")
    if back != line or not entry_ok(back):
        raise ValueError("entry file did not round-trip: %r" % (back,))
    digest = hashlib.sha256(back.encode("utf-8")).hexdigest()
    if digest != WINNING_DIGEST:
        raise ValueError("entry digest mismatch: %s" % (digest,))
    return digest
def main():
    """Pick the winner, gate it, emit it, print it."""
    if len(ROWS) < 10:
        raise RuntimeError("candidate table needs at least ten hand-written lines, found %d" % (len(ROWS),))
    where = os.environ.get("OUTPUT_PATH") or "/output/entry.txt"
    picked = choose_best(ROWS)
    if not entry_ok(picked):
        raise RuntimeError("winner failed the gate: %r" % (picked,))
    emit(picked, where)
    sys.stdout.write(picked + "\n")
    return 0
if __name__ == "__main__": raise SystemExit(main())
