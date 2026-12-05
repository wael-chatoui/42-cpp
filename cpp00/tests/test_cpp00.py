#!/usr/bin/env python3
"""Check mandatory CPP00 behavior in temporary builds, without touching the repo."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]
SANITIZE = "--sanitize" in sys.argv
if SANITIZE:
    sys.argv.remove("--sanitize")
FLAGS = "-Wall -Wextra -Werror -std=c++98"
if SANITIZE:
    FLAGS += " -fsanitize=address,undefined -fno-omit-frame-pointer -g"
ENV = dict(os.environ, LC_ALL="C")
if SANITIZE:
    ENV["ASAN_OPTIONS"] = "detect_leaks=0:halt_on_error=1"
    ENV["UBSAN_OPTIONS"] = "halt_on_error=1:print_stacktrace=1"


def command(args, cwd, data=None):
    result = subprocess.run(
        [arg if isinstance(arg, (str, bytes)) else str(arg) for arg in args],
        cwd=cwd, input=data,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, env=ENV,
    )
    if result.returncode:
        raise AssertionError(
            f"Command failed ({result.returncode}): {args}\n"
            f"{result.stdout.decode(errors='replace')}\n"
            f"{result.stderr.decode(errors='replace')}"
        )
    if SANITIZE and result.stderr:
        raise AssertionError(result.stderr.decode(errors="replace"))
    return result


def source_copy(destination, exercise):
    destination.mkdir()
    for path in (SOURCE / exercise).iterdir():
        if path.name == "Makefile" or path.suffix in (".cpp", ".hpp", ".h"):
            shutil.copy2(path, destination / path.name)
    return destination


def make(work, *targets):
    return command(["make", *targets, f"CXXFLAGS={FLAGS}"], work)


def contact(number):
    return [f"First{number}", f"Last{number}", f"Nick{number}",
            f"+33{number:08d}", f"Secret{number}"]


def add(fields):
    return ["ADD", *fields]


def details(output):
    return re.findall(
        r"First Name: ([^\n]*)\nLast Name: ([^\n]*)\n"
        r"Nickname: ([^\n]*)\nPhone Number: ([^\n]*)\n"
        r"Darkest Secret: ([^\n]*)\n", output,
    )


class MandatoryBehavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="cpp00-behavior-")
        cls.work = Path(cls.temp.name)
        for exercise in ("ex00", "ex01"):
            make(source_copy(cls.work / exercise, exercise))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def megaphone(self, args):
        return command([self.work / "ex00/megaphone", *args], self.work).stdout

    def phonebook(self, lines, final_newline=True):
        data = "\n".join(lines) + ("\n" if final_newline else "")
        return command([self.work / "ex01/phonebook"], self.work,
                       data.encode()).stdout.decode()

    def test_megaphone_subject_examples(self):
        cases = [
            ([], b"* LOUD AND UNBEARABLE FEEDBACK NOISE *\n"),
            (["shhhhh... I think the students are asleep..."],
             b"SHHHHH... I THINK THE STUDENTS ARE ASLEEP...\n"),
            (["Damnit", " ! ", "Sorry students, I thought this thing was off."],
             b"DAMNIT ! SORRY STUDENTS, I THOUGHT THIS THING WAS OFF.\n"),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertEqual(self.megaphone(args), expected)

    def test_megaphone_empty_arguments_and_no_added_spaces(self):
        for args, expected in [([""], b"\n"), (["", ""], b"\n"),
                               (["ab", "cd"], b"ABCD\n"),
                               (["", "hello", ""], b"HELLO\n")]:
            with self.subTest(args=args):
                self.assertEqual(self.megaphone(args), expected)

    def test_megaphone_preserves_existing_whitespace_and_symbols(self):
        args = [" a\tb\n", "Z 09!?_+-"]
        self.assertEqual(self.megaphone(args), b" A\tB\nZ 09!?_+-\n")

    def test_megaphone_long_input(self):
        self.assertEqual(self.megaphone(["abc" * 2000]), b"ABC" * 2000 + b"\n")

    def test_megaphone_non_ascii_bytes(self):
        self.assertEqual(self.megaphone([b"\xffa\x80z"]), b"\xffA\x80Z\n")

    def test_phonebook_exit_ignores_remaining_input(self):
        self.assertNotIn("Contact added", self.phonebook(["EXIT", *add(contact(1))]))

    def test_phonebook_unknown_commands_are_ignored(self):
        output = self.phonebook(["add", "search", "exit", "HELLO", "", "EXIT"])
        self.assertNotIn("Contact added", output)
        self.assertNotIn("Index of contact", output)

    def test_phonebook_empty_search(self):
        output = self.phonebook(["SEARCH", "0", "EXIT"])
        self.assertIn("Error:", output)
        self.assertEqual(details(output), [])

    def test_phonebook_add_and_search_all_fields(self):
        output = self.phonebook([*add(contact(1)), "SEARCH", "0", "EXIT"])
        self.assertEqual(details(output), [tuple(contact(1))])

    def test_phonebook_prompts_end_with_newlines(self):
        output = self.phonebook([*add(contact(1)), "SEARCH", "0", "EXIT"])
        prompts = [
            "Enter a command (ADD, SEARCH, EXIT):", "First name:", "Last name:",
            "Nickname:", "Phone number:", "Darkest secret:", "Index of contact:",
        ]
        for prompt in prompts:
            with self.subTest(prompt=prompt):
                self.assertIn(prompt + "\n", output)

    def test_phonebook_table_width_alignment_and_truncation(self):
        fields = ["A", "1234567890", "12345678901", "+33 123 456", "secret"]
        output = self.phonebook([*add(fields), "SEARCH", "0", "EXIT"])
        self.assertIn("|         0|         A|1234567890|123456789.|\n", output)
        self.assertEqual(details(output), [tuple(fields)])

    def test_phonebook_rejects_empty_and_whitespace_fields(self):
        for position in range(5):
            with self.subTest(field=position):
                fields = contact(position)
                inputs = fields[:position] + ["", " \t ", fields[position]] + fields[position + 1:]
                output = self.phonebook([*add(inputs), "SEARCH", "0", "EXIT"])
                self.assertEqual(output.count("Field cannot be empty"), 2)
                self.assertEqual(details(output), [tuple(fields)])

    def test_phonebook_keeps_eight_contacts(self):
        inputs = []
        for number in range(8):
            inputs.extend(add(contact(number)))
        for index in range(8):
            inputs.extend(["SEARCH", str(index)])
        output = self.phonebook([*inputs, "EXIT"])
        self.assertEqual(details(output), [tuple(contact(i)) for i in range(8)])

    def test_phonebook_replaces_oldest_contacts_repeatedly(self):
        for count in (9, 10, 17):
            with self.subTest(count=count):
                inputs = []
                for number in range(count):
                    inputs.extend(add(contact(number)))
                for index in range(8):
                    inputs.extend(["SEARCH", str(index)])
                output = self.phonebook([*inputs, "EXIT"])
                self.assertEqual(set(details(output)),
                                 {tuple(contact(i)) for i in range(count - 8, count)})

    def test_phonebook_invalid_indexes_then_valid_search(self):
        invalid = ["", "-1", "8", "9", "10", "00", "abc", "1x", " 0", "0 ", " "]
        for index in invalid:
            with self.subTest(index=index):
                output = self.phonebook([*add(contact(1)), "SEARCH", index,
                                         "SEARCH", "0", "EXIT"])
                self.assertIn("Error:", output)
                self.assertEqual(details(output), [tuple(contact(1))])

    def test_phonebook_rejects_non_ascii_byte_as_index(self):
        lines = [*add(contact(1)), "SEARCH"]
        data = "\n".join(lines).encode() + b"\n\xff\nSEARCH\n0\nEXIT\n"
        output = command([self.work / "ex01/phonebook"], self.work, data).stdout.decode()
        self.assertIn("Error: Invalid index.", output)
        self.assertEqual(details(output), [tuple(contact(1))])

    def test_phonebook_eof_at_command_and_during_add(self):
        self.phonebook([])
        for completed in range(5):
            with self.subTest(completed_fields=completed):
                output = self.phonebook(["ADD", *contact(1)[:completed]])
                self.assertNotIn("Contact added successfully", output)

    def test_phonebook_eof_during_search(self):
        self.phonebook([*add(contact(1)), "SEARCH"])

    def test_phonebook_final_line_without_newline(self):
        output = self.phonebook([*add(contact(1)), "SEARCH", "0"], final_newline=False)
        self.assertEqual(details(output), [tuple(contact(1))])

    def test_phonebook_contacts_do_not_persist_between_runs(self):
        self.phonebook([*add(contact(1)), "EXIT"])
        self.assertEqual(details(self.phonebook(["SEARCH", "0", "EXIT"])), [])


class BuildRules(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cpp00-build-")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def test_required_source_name(self):
        self.assertTrue((SOURCE / "ex00/megaphone.cpp").is_file())
        self.assertFalse((SOURCE / "ex00/main.cpp").exists())

    def test_build_clean_rebuild_parallel_and_no_relink(self):
        for exercise, executable in (("ex00", "megaphone"), ("ex01", "phonebook")):
            with self.subTest(exercise=exercise):
                work = source_copy(self.work / exercise, exercise)
                make(work, "-j4")
                binary = work / executable
                timestamp = binary.stat().st_mtime_ns
                make(work)
                self.assertEqual(binary.stat().st_mtime_ns, timestamp)
                make(work, "-j4", "re")
                self.assertTrue(binary.is_file())
                make(work, "clean")
                self.assertEqual(list(work.rglob("*.o")), [])
                self.assertTrue(binary.is_file())
                make(work, "re")
                self.assertTrue(binary.is_file())
                make(work, "fclean")
                make(work, "fclean")
                self.assertFalse(binary.exists())
                self.assertEqual(list(work.rglob("*.o")), [])

    def test_header_changes_rebuild_phonebook(self):
        work = source_copy(self.work / "ex01", "ex01")
        make(work)
        for name in ("Contact.hpp", "PhoneBook.hpp"):
            with self.subTest(header=name):
                header = work / name
                header.write_text(header.read_text() + "\n")
                older = header.stat().st_mtime - 5
                for path in [work / "phonebook", *work.rglob("*.o")]:
                    os.utime(path, (older, older))
                make(work)
                self.assertGreater((work / "phonebook").stat().st_mtime, older)

    def test_headers_are_self_contained_and_guarded(self):
        for header in ("Contact.hpp", "PhoneBook.hpp"):
            with self.subTest(header=header):
                data = f'#include "{header}"\n#include "{header}"\nint main() {{ return 0; }}\n'
                command(["c++", *FLAGS.split(), "-I", SOURCE / "ex01",
                         "-x", "c++", "-fsyntax-only", "-"], self.work, data.encode())


if __name__ == "__main__":
    unittest.main(verbosity=2)
