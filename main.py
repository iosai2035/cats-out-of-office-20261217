#!/usr/bin/env python3
"""Cat's Out-of-Office: pick the strongest feline auto-reply, deterministically.

The competition gate is simple (one UTF-8 line, 1-200 characters, written to
/output/entry.txt), but the judging is not: subject clarity first, then a real
laugh, then unmistakable cat voice, then speed of landing, then freshness.
This program encodes that order. It holds a curated bank of original
candidate auto-replies, each tagged with the comic mechanism it uses and
hand-rated on the judge's axes, and scores every candidate with weights that
mirror the judging order. No randomness, no network, standard library only:
the same bank always crowns the same winner.

Comedy principles baked into the scoring (from the research pass):
  * setup promises one thing, the punchline breaks it;
  * rule of three -- two straight beats, the third breaks;
  * funniest word last, nothing after it;
  * specificity (exact times, numbers, objects) beats vagueness;
  * deadpan corporate register colliding with feline priorities;
  * every word must serve the turn -- brevity is rewarded.
"""

import sys
from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 200
DEFAULT_OUTPUT = "/output/entry.txt"

# Stock cat puns and cliches the brief explicitly warns against. Any
# candidate leaning on one is penalised hard: freshness is a judging axis.
STOCK_PHRASES = (
    "purr-fect",
    "purrfect",
    "right meow",
    "claw-some",
    "clawsome",
    "knocked your email",
    "knocked it off the desk",
    "contact my backup",
    "cat-astrophic",
    "fur real",
    "pawsitively",
)

# Trailing qualifiers that step on the punchline after it lands.
TRAILING_QUALIFIERS = (
    "thank you",
    "thanks",
    "sorry",
    "please",
    "regards",
    "sincerely",
    "by the way",
    "in advance",
)


@dataclass(frozen=True)
class Candidate:
    """One candidate auto-reply with its mechanism and judge-axis ratings.

    Ratings are 0-10 hand scores:
      subject     -- instantly readable as a cat's out-of-office reply for
                     an owner who is away on vacation;
      cat_voice   -- sounds like a cat (habits, priorities, self-importance),
                     not a generic office worker;
      turn        -- strength of the comic turn / laugh;
      specificity -- exact times, numbers and objects over vague claims.
    """

    text: str
    mechanism: str
    subject: int
    cat_voice: int
    turn: int
    specificity: int


# ---------------------------------------------------------------------------
# The bank: ~30 original candidates, each built around a different angle --
# acting-manager delegation, revised feeding instructions, naps booked as
# meetings, the inbox claimed as territory, urgency re-ranked below dinner,
# the owner reported for abandoning their post, and so on.
# ---------------------------------------------------------------------------
CANDIDATES = (
    Candidate(
        "Auto-reply: my human is on vacation until Monday and left me in "
        "charge, so you have been reassigned to opening cans at 6 a.m.",
        "acting-manager delegation: corporate reassignment lands on can duty",
        subject=10, cat_voice=10, turn=10, specificity=9,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left me, "
        "the cat, detailed feeding instructions, which I have reviewed, "
        "revised, and doubled.",
        "rule of three: reviewed, revised, doubled",
        subject=10, cat_voice=9, turn=9, specificity=6,
    ),
    Candidate(
        "Auto-reply: my human is on vacation until Monday and left me in "
        "charge; the only deadline here is dinner, which was four minutes ago.",
        "urgency inversion: dinner outranks every deadline",
        subject=10, cat_voice=9, turn=9, specificity=9,
    ),
    Candidate(
        "Out of office: my owner is on vacation until Monday without my "
        "approval, so I have taken charge and denied all further leave, "
        "starting with yours.",
        "unapproved absence: the cat denies the reader's leave",
        subject=10, cat_voice=9, turn=9, specificity=5,
    ),
    Candidate(
        "Auto-reply from the cat: my owner is on vacation until Monday. "
        "Your email has been received, sat on, and will be ignored from "
        "a warm spot.",
        "rule of three: received, sat on, ignored",
        subject=9, cat_voice=10, turn=8, specificity=5,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left me "
        "in charge, so all urgent matters will be reviewed after my "
        "3 p.m. nap, which is also urgent.",
        "hinge echo: the nap is reclassified as urgent",
        subject=10, cat_voice=9, turn=8, specificity=8,
    ),
    Candidate(
        "Auto-reply: my owner is on vacation until Monday and left me in "
        "charge; I have cancelled all meetings, approved extra tuna, and "
        "promoted myself to management.",
        "rule of three ending in self-promotion",
        subject=10, cat_voice=9, turn=8, specificity=4,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday; I have "
        "claimed this inbox, slept in it, and will defend it from urgent emails.",
        "territory claim: the inbox as a sleeping spot",
        subject=10, cat_voice=10, turn=8, specificity=4,
    ),
    Candidate(
        "Auto-reply: my human is on vacation until Monday and left me in "
        "charge, a decision I have already used to double my food budget.",
        "budget authority abused within one sentence",
        subject=10, cat_voice=9, turn=8, specificity=6,
    ),
    Candidate(
        "Out of office: my owner is on vacation until Monday. I am the "
        "cat. I will respond to urgent emails in the order they fail to "
        "interest me.",
        "indifference ranking: triage by boredom",
        subject=9, cat_voice=9, turn=8, specificity=3,
    ),
    Candidate(
        "Auto-reply: my human is on vacation until Monday and left me in "
        "charge; all decisions are postponed, except the one about my "
        "bowl, which is empty.",
        "single exception: the empty bowl",
        subject=10, cat_voice=9, turn=8, specificity=6,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday without "
        "consulting me, so I have scheduled a nap in every meeting slot "
        "until further notice.",
        "calendar takeover: naps replace meetings",
        subject=10, cat_voice=9, turn=7, specificity=4,
    ),
    Candidate(
        "Auto-reply: my owner is on vacation until Monday and left me in "
        "charge; your request has been filed under the rug, next to a "
        "toy mouse from 2023.",
        "filing system: under the rug with the mouse",
        subject=10, cat_voice=9, turn=7, specificity=8,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday. As acting "
        "manager I have approved my own promotion, effective immediately, "
        "retroactive to breakfast.",
        "self-promotion backdated to breakfast",
        subject=10, cat_voice=8, turn=8, specificity=6,
    ),
    Candidate(
        "Auto-reply from the cat: my owner is on vacation until Monday "
        "and left a sitter, whom I am currently training to open cans "
        "on sight.",
        "staff training: the sitter learns can duty",
        subject=10, cat_voice=9, turn=7, specificity=4,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left "
        "me in charge, so the office chair is mine now and all emails "
        "are beneath me.",
        "chair claim with a status pun kept deadpan",
        subject=10, cat_voice=8, turn=6, specificity=3,
    ),
    Candidate(
        "Auto-reply: my owner is on vacation until Monday. I have "
        "reviewed the inbox and knocked only the unimportant messages "
        "onto the floor, which was all of them.",
        "floor filing: every message fails review",
        subject=10, cat_voice=9, turn=7, specificity=3,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left "
        "me in charge; emergencies will be handled by staring at them "
        "until they leave.",
        "emergency protocol: staring",
        subject=10, cat_voice=9, turn=7, specificity=3,
    ),
    Candidate(
        "Auto-reply: my human is on vacation until Monday, having "
        "abandoned their post and their cat; I have assumed command and "
        "the warm spot on the sofa.",
        "abandoned post: command and sofa seized",
        subject=10, cat_voice=9, turn=7, specificity=4,
    ),
    Candidate(
        "Out of office: my owner is on vacation until Monday and left "
        "me in charge, so today's agenda is breakfast, a nap, and "
        "judging you silently.",
        "agenda of three: breakfast, nap, judgement",
        subject=10, cat_voice=9, turn=6, specificity=4,
    ),
    Candidate(
        "Auto-reply from the cat: my human is on vacation until Monday. "
        "If this is urgent, please understand that so is the sunbeam "
        "currently crossing the carpet.",
        "competing urgency: the sunbeam",
        subject=10, cat_voice=10, turn=7, specificity=5,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left "
        "me in charge; I have read your email, blinked slowly, and "
        "decided it can wait until the bowl is full.",
        "slow blink as an official decision",
        subject=10, cat_voice=10, turn=6, specificity=4,
    ),
    Candidate(
        "Auto-reply: my owner is on vacation until Monday and left me "
        "in charge, so all passwords have been changed to sounds only "
        "I can make.",
        "security policy only a cat can pass",
        subject=10, cat_voice=8, turn=7, specificity=3,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday. I am "
        "covering their duties, which so far consist of sitting in "
        "their chair and being admired.",
        "covering duties redefined as being admired",
        subject=10, cat_voice=8, turn=6, specificity=3,
    ),
    Candidate(
        "Auto-reply: my human is on vacation until Monday and left me "
        "in charge; the quarterly review is cancelled, but the "
        "5 a.m. wake-up call remains mandatory.",
        "one meeting survives: the 5 a.m. wake-up",
        subject=10, cat_voice=9, turn=7, specificity=8,
    ),
    Candidate(
        "Out of office: my owner is on vacation until Monday and left "
        "me in charge, so I have moved every deadline to after dinner, "
        "including dinner.",
        "deadline recursion: dinner itself postponed",
        subject=10, cat_voice=8, turn=6, specificity=4,
    ),
    Candidate(
        "Auto-reply from the cat: my human is on vacation until Monday "
        "and left instructions, a sitter, and insufficient tuna, in "
        "that order of seriousness.",
        "ranked grievances: tuna shortage last and worst",
        subject=10, cat_voice=9, turn=7, specificity=5,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left "
        "me in charge, so your email will be answered by whoever "
        "refills my bowl first.",
        "delegation auction: answer goes to the feeder",
        subject=10, cat_voice=9, turn=7, specificity=4,
    ),
    Candidate(
        "Auto-reply: my owner is on vacation until Monday. I have "
        "taken over the desk, the chair, and the moral high ground.",
        "takeover list ending on moral high ground",
        subject=10, cat_voice=8, turn=6, specificity=3,
    ),
    Candidate(
        "Out of office: my human is on vacation until Monday and left "
        "me in charge; please direct all questions to the cardboard "
        "box, where I will be sitting.",
        "office location: inside the cardboard box",
        subject=10, cat_voice=10, turn=6, specificity=4,
    ),
    Candidate(
        "Auto-reply: my human is on vacation until Monday and left me "
        "in charge; their annual performance review is now overdue and "
        "currently unfavourable.",
        "performance review: the absent owner is being graded",
        subject=10, cat_voice=8, turn=7, specificity=4,
    ),
    Candidate(
        "Out of office: my owner is on vacation until Monday and left "
        "me with a sitter, who has been informed that breakfast is at "
        "6 a.m. and negotiation is not available.",
        "sitter briefing: breakfast time is non-negotiable",
        subject=10, cat_voice=9, turn=7, specificity=8,
    ),
)

# Subject signals every serious contender must carry. The brief ranks
# subject clarity first -- off-subject loses to anything on-subject -- so
# the scorer verifies the signals mechanically instead of trusting ratings.
OOO_MARKERS = ("auto-reply", "out of office")
OWNER_MARKERS = ("my human", "my owner")


def gate_ok(text: str) -> bool:
    """The hard competition gate: one line, 1-200 characters."""
    return 1 <= len(text) <= MAX_CHARS and "\n" not in text and "\r" not in text


def word_count(text: str) -> int:
    return len(text.split())


def score(candidate: Candidate) -> float:
    """Score one candidate; higher is funnier under the judge's ordering.

    Subject clarity, cat voice and the comic turn carry the heaviest
    weights, exactly as the brief ranks them. Specificity supports the
    turn. Structural bonuses reward a tight landing (14-24 words, punch
    word last); structural penalties punish stock puns, trailing
    qualifiers after the punchline, and second sentences that dilute it.
    Gate failures score negative infinity so they can never win.
    """
    text = candidate.text
    if not gate_ok(text):
        return float("-inf")

    total = (
        candidate.subject * 4.0
        + candidate.cat_voice * 3.5
        + candidate.turn * 4.0
        + candidate.specificity * 1.5
    )

    words = word_count(text)
    if 14 <= words <= 24:
        total += 6.0  # lands quickly, in one breath
    elif words < 14:
        total += 2.0  # possibly too thin to set up the turn
    else:
        total -= (words - 24) * 0.8  # every extra word must earn its place

    lowered = text.lower()
    for phrase in STOCK_PHRASES:
        if phrase in lowered:
            total -= 25.0  # stock pun / cliche: freshness axis collapses

    # Subject clarity is judged first, so verify it mechanically: the line
    # must announce itself as an auto-reply, name the vacation, and make
    # clear whose absence it covers. Missing any signal is expensive.
    if not any(marker in lowered for marker in OOO_MARKERS):
        total -= 15.0
    if "vacation" not in lowered:
        total -= 15.0
    if not any(marker in lowered for marker in OWNER_MARKERS):
        total -= 10.0

    # Exact clock times are the cheapest specificity there is.
    if "a.m." in lowered or "p.m." in lowered:
        total += 2.0

    # A second sentence usually means the punchline was not last. Clock
    # abbreviations ("6 a.m.", "3 p.m.") are not sentence breaks, so
    # neutralise them before looking for a real full stop.
    body = (
        text.replace("a.m.", "am").replace("p.m.", "pm").rstrip(".!?")
    )
    if ". " in body or "! " in body or "? " in body:
        total -= 4.0

    # Trailing qualifiers after the final clause step on the punchline.
    tail = lowered.rsplit(",", 1)[-1]
    for qualifier in TRAILING_QUALIFIERS:
        if qualifier in tail:
            total -= 5.0

    # Punch-last bonus: a short final clause means the funniest word is
    # doing the closing work with nothing after it.
    final_clause_words = len(text.rsplit(",", 1)[-1].split())
    if final_clause_words <= 7:
        total += 3.0

    return total


def ranked(candidates=CANDIDATES):
    """All candidates, best first; ties broken by bank order (stable)."""
    return sorted(candidates, key=score, reverse=True)


def best_line(candidates=CANDIDATES) -> str:
    """The winning auto-reply. Deterministic: same bank, same winner."""
    winner = ranked(candidates)[0]
    if not gate_ok(winner.text):
        raise ValueError("no candidate passes the 1-200 character gate")
    return winner.text


def main(argv=None) -> str:
    argv = list(sys.argv[1:] if argv is None else argv)
    output = Path(argv[0]) if argv else Path(DEFAULT_OUTPUT)
    line = best_line()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(line + "\n", encoding="utf-8")
    print(line)
    return line


if __name__ == "__main__":
    main()
