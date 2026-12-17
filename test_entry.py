#!/usr/bin/env python3
"""Tests for the Cat's Out-of-Office entry.

Covers the hard gate (one line, 1-200 chars), determinism, the scoring
penalties that keep stock puns and overlong lines from winning, the file
output of main(), and the subject signals the winning line must carry
(cat, vacationing owner, out-of-office auto-reply).
"""

import tempfile
import unittest
from pathlib import Path

import main
from main import CANDIDATES, Candidate, best_line, gate_ok, ranked, score


class GateTests(unittest.TestCase):
    def test_winner_passes_gate(self):
        line = best_line()
        self.assertTrue(gate_ok(line))
        self.assertGreaterEqual(len(line), 1)
        self.assertLessEqual(len(line), 200)

    def test_winner_is_single_line(self):
        line = best_line()
        self.assertNotIn("\n", line)
        self.assertNotIn("\r", line)

    def test_gate_rejects_empty_and_overlong(self):
        self.assertFalse(gate_ok(""))
        self.assertFalse(gate_ok("x" * 201))
        self.assertTrue(gate_ok("x" * 200))

    def test_gate_rejects_newline(self):
        self.assertFalse(gate_ok("first line\nsecond line"))

    def test_every_candidate_passes_gate(self):
        for candidate in CANDIDATES:
            self.assertTrue(gate_ok(candidate.text), candidate.text)


class ScoringTests(unittest.TestCase):
    def test_deterministic_best(self):
        self.assertEqual(best_line(), best_line())
        self.assertEqual(ranked()[0].text, best_line())

    def test_bank_is_substantial_and_unique(self):
        self.assertGreaterEqual(len(CANDIDATES), 28)
        texts = [c.text for c in CANDIDATES]
        self.assertEqual(len(texts), len(set(texts)))

    def test_stock_pun_is_penalised(self):
        punny = Candidate(
            "Auto-reply: my human is on vacation until Monday and this "
            "inbox is purr-fectly fine without them, right meow.",
            "stock puns", subject=10, cat_voice=10, turn=10, specificity=10,
        )
        self.assertLess(score(punny), score(ranked()[0]))

    def test_overlong_candidate_cannot_win(self):
        overlong = Candidate(
            "Auto-reply: " + "my human is on vacation and " * 12,
            "overlong", subject=10, cat_voice=10, turn=10, specificity=10,
        )
        self.assertFalse(gate_ok(overlong.text))
        self.assertEqual(score(overlong), float("-inf"))

    def test_missing_subject_signals_are_penalised(self):
        on_subject = Candidate(
            "Auto-reply: my human is on vacation until Monday and left me "
            "in charge of the bowl.",
            "on subject", subject=9, cat_voice=9, turn=9, specificity=9,
        )
        off_subject = Candidate(
            "Hello, I am a cat and I enjoy sitting in warm places all day "
            "while nobody is watching me.",
            "off subject", subject=9, cat_voice=9, turn=9, specificity=9,
        )
        self.assertLess(score(off_subject), score(on_subject) - 20)

    def test_clock_abbreviation_is_not_a_second_sentence(self):
        # "3 p.m. nap" must not be read as a sentence break; only a real
        # second sentence earns the dilution penalty.
        with_clock = Candidate(
            "Auto-reply: my human is on vacation until Monday and left me "
            "in charge until my 3 p.m. nap.",
            "clock", subject=9, cat_voice=9, turn=9, specificity=9,
        )
        two_sentences = Candidate(
            "Auto-reply: my human is on vacation until Monday and left me "
            "in charge. The nap is at three.",
            "two sentences", subject=9, cat_voice=9, turn=9, specificity=9,
        )
        self.assertGreater(score(with_clock), score(two_sentences))

    def test_trailing_qualifier_is_penalised(self):
        clean = Candidate(
            "Auto-reply: my human is on vacation until Monday and left me "
            "in charge of the bowl.",
            "clean", subject=9, cat_voice=9, turn=9, specificity=9,
        )
        trailing = Candidate(
            "Auto-reply: my human is on vacation until Monday and left me "
            "in charge of the bowl, thank you so much.",
            "trailing", subject=9, cat_voice=9, turn=9, specificity=9,
        )
        self.assertLess(score(trailing), score(clean))


class WinnerSignalTests(unittest.TestCase):
    def test_winner_carries_subject_signals(self):
        line = best_line().lower()
        # Out-of-office auto-reply framing.
        self.assertTrue(
            "auto-reply" in line or "out of office" in line, line
        )
        # Owner away on vacation.
        self.assertIn("vacation", line)
        self.assertTrue("human" in line or "owner" in line, line)
        # A cat is speaking: feline duty/priority vocabulary.
        self.assertTrue(
            any(word in line for word in ("can", "bowl", "nap", "tuna", "cat")),
            line,
        )

    def test_winner_has_no_stock_pun(self):
        line = best_line().lower()
        for phrase in main.STOCK_PHRASES:
            self.assertNotIn(phrase, line)


class MainOutputTests(unittest.TestCase):
    def test_main_writes_file_in_temp_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "entry.txt"
            returned = main.main([str(target)])
            written = target.read_text(encoding="utf-8")
            self.assertEqual(written, returned + "\n")
            self.assertEqual(returned, best_line())
            self.assertTrue(gate_ok(written.rstrip("\n")))

    def test_main_is_deterministic_across_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "a.txt"
            second = Path(tmp) / "b.txt"
            main.main([str(first)])
            main.main([str(second)])
            self.assertEqual(
                first.read_text(encoding="utf-8"),
                second.read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
