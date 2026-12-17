# Cat's Out-of-Office

[![make.fun](https://make.fun/badge/u-geanvitor1-cat-s-out-of-office-aa7fccc5.svg)](https://make.fun/bounty/u-geanvitor1-cat-s-out-of-office-aa7fccc5?utm_source=github&utm_medium=readme&utm_campaign=u-geanvitor1-cat-s-out-of-office-aa7fccc5)
[![rank](https://make.fun/badge/u-geanvitor1-cat-s-out-of-office-aa7fccc5/iosai2035/cats-out-of-office-20261217/rank.svg)](https://make.fun/bounty/u-geanvitor1-cat-s-out-of-office-aa7fccc5?utm_source=github&utm_medium=readme&utm_campaign=u-geanvitor1-cat-s-out-of-office-aa7fccc5)
[![reward](https://make.fun/badge/u-geanvitor1-cat-s-out-of-office-aa7fccc5/iosai2035/cats-out-of-office-20261217/reward.svg)](https://make.fun/bounty/u-geanvitor1-cat-s-out-of-office-aa7fccc5?utm_source=github&utm_medium=readme&utm_campaign=u-geanvitor1-cat-s-out-of-office-aa7fccc5)

A one-line program for the make.fun bounty "Cat's Out-of-Office": write the
out-of-office email auto-reply a cat sets up while its owner is away on
vacation. The program writes exactly one short line (UTF-8, 1-200 characters)
to `/output/entry.txt`.

## The winning line

> Auto-reply: my human is on vacation until Monday and left me in charge, so you have been reassigned to opening cans at 6 a.m.

## Why it works

- **Subject first.** "Auto-reply", "my human", "on vacation until Monday"
  and "left me in charge" establish the whole premise in the first half of
  the sentence: this is a cat's out-of-office reply, written because the
  owner is away. Nothing is left to guess.
- **The turn.** The setup promises a responsible acting manager. The
  punchline breaks that promise with deadpan corporate language: the
  reader has not been given a backup contact, they have been *reassigned* —
  to opening cans. The cat treats the sender as staff.
- **Cat voice.** "My human" is how a cat refers to its owner, and the one
  duty the cat delegates is the only duty a cat actually cares about.
  The self-importance is in the verb: cats do not ask, they reassign.
- **Specificity and punch-last.** "at 6 a.m." is an exact, slightly
  unreasonable hour, and it is the last thing in the line — nothing after
  the punchline steps on it.
- **Freshness.** No stock puns (no "purr-fect", no "right meow"), no
  knocked-off-the-desk cliche, no generic "contact my backup". The joke is
  the collision between office procedure and feline priorities.

## Approach

Rather than hard-coding one line, `main.py` holds a curated bank of 32
original candidate auto-replies. Each candidate is tagged with its comic
mechanism (acting-manager delegation, revised feeding instructions, naps
booked as meetings, the inbox claimed as territory, urgency re-ranked below
dinner, the owner reported for abandoning their post, an overdue and
unfavourable performance review, and more) and hand-rated on the judge's
axes: subject clarity, cat voice, strength of the comic turn, and
specificity.

A deterministic scoring function then ranks the bank with weights that
mirror the judging order — subject, cat voice and turn heaviest — plus
structural rules drawn from comedy craft:

- brevity bonus for lines of 14-24 words (lands in one breath);
- punch-last bonus for a short final clause;
- mechanical subject verification — the line must announce itself as an
  auto-reply, name the vacation, and say whose absence it covers, because
  the brief ranks subject clarity above everything else;
- a small bonus for exact clock times, the cheapest specificity there is;
- heavy penalties for stock cat puns and cliches;
- penalties for trailing qualifiers after the punchline and for second
  sentences that dilute it (clock abbreviations like "6 a.m." are not
  sentence breaks and are exempt);
- a hard gate rejecting anything outside 1-200 characters or containing a
  newline.

The winner above is what the scorer crowns. The program is standard-library
only, uses no network and no randomness: the same bank always produces the
same line.

## How to run

```sh
python3 main.py                  # writes /output/entry.txt and prints the line
python3 main.py /tmp/entry.txt   # or write to a path of your choice
```

## Tests

```sh
python3 -m py_compile main.py test_entry.py
python3 -m unittest -v
```

The tests cover the 1-200 character single-line gate, determinism, the
stock-pun, overlong, off-subject and trailing-qualifier penalties, the
clock-abbreviation exemption, file output via `main()`, and the subject
signals (auto-reply framing, vacationing owner, feline speaker) the
winning line must carry.
