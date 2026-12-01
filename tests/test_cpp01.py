#!/usr/bin/env python3
"""CPP01 subject 11.1: build and behavior tests in disposable copies."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAMES = ['zombie', 'horde', 'brain', 'violence', 'replace', 'harl', 'harlFilter']


class CPP01(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='cpp01-tests-')
        cls.base = pathlib.Path(cls.tmp.name)
        for i in range(7):
            target = cls.base / ('ex%02d' % i)
            shutil.copytree(ROOT / target.name, target,
                            ignore=shutil.ignore_patterns('obj', *NAMES))
            result = subprocess.run(['make'], cwd=target, capture_output=True, text=True)
            if result.returncode:
                raise AssertionError(result.stdout + result.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_ex(self, i, *args):
        return subprocess.run([str(self.base / ('ex%02d' % i) / NAMES[i]), *args],
                              capture_output=True, text=True)

    def harness(self, i, source, sources):
        directory = self.base / ('ex%02d' % i)
        test = directory / 'test.cpp'
        test.write_text(source)
        binary = directory / 'test'
        result = subprocess.run(['c++', '-Wall', '-Wextra', '-Werror', '-std=c++98',
                                 '-fsanitize=address,undefined', '-g', str(test),
                                 *[str(directory / s) for s in sources], '-o', str(binary)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run([str(binary)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        return result.stdout

    def test_zombie_lifetimes(self):
        output = self.harness(0, '''#include "Zombie.hpp"
#include "Zombie.hpp"
#include <iostream>
int main() { Zombie *z = newZombie("heap"); z->announce();
randomChump("stack"); std::cout << "returned\\n"; delete z; }
''', ['Zombie.cpp', 'newZombie.cpp', 'randomChump.cpp'])
        self.assertEqual(output.splitlines(), ['heap: BraiiiiiiinnnzzzZ...',
            'stack: BraiiiiiiinnnzzzZ...', 'stack: destroyed', 'returned', 'heap: destroyed'])

    def test_horde_bounds_and_destruction(self):
        output = self.harness(1, '''#include "Zombie.hpp"
#include "Zombie.hpp"
int main() { if (zombieHorde(0, "x") || zombieHorde(-2, "x")) return 1;
Zombie *z = zombieHorde(4, "horde");
for (int i = 0; i < 4; ++i) z[i].announce(); delete [] z; }
''', ['Zombie.cpp', 'zombieHorde.cpp'])
        self.assertEqual(output.splitlines(), ['horde: BraiiiiiiinnnzzzZ...'] * 4 +
                         ['horde: destroyed'] * 4)

    def test_addresses_and_values(self):
        result = self.run_ex(2)
        self.assertEqual(result.returncode, 0)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 6)
        self.assertEqual(len(set(lines[:3])), 1)
        self.assertEqual(lines[3:], ['HI THIS IS BRAIN'] * 3)

    def test_weapon_alias_and_unarmed(self):
        result = self.run_ex(3)
        self.assertEqual(result.stdout.splitlines(), [
            'Bob attacks with their crude spiked club',
            'Bob attacks with their some other type of club', 'Jim is unarmed',
            'Jim attacks with their crude spiked club',
            'Jim attacks with their some other type of club'])
        self.harness(3, '''#include "HumanA.hpp"
#include "HumanA.hpp"
#include "HumanB.hpp"
#include "HumanB.hpp"
int main() { Weapon w("first"); const std::string &type = w.getType();
HumanA a("A", w); HumanB b("B"); b.attack(); b.setWeapon(w);
w.setType("second"); if (type != "second") return 1; a.attack(); b.attack(); }
''', ['Weapon.cpp', 'HumanA.cpp', 'HumanB.cpp'])

    def test_replacement_cases(self):
        cases = [(b'', 'a', 'b', b''), (b'aaaaa', 'aa', 'X', b'XXa'),
                 (b'ab\nab', 'ab', 'abab', b'abab\nabab'),
                 (b'ab\nlast', 'ab', '', b'\nlast'),
                 (b'no match\n', 'x', 'y', b'no match\n'),
                 (b'A\x00A', 'A', 'B', b'B\x00B'),
                 (b'a' * 4095 + b'XY' + b'z' * 4096, 'XY', '!',
                  b'a' * 4095 + b'!' + b'z' * 4096)]
        for data, search, replacement, expected in cases:
            with self.subTest(data=data, search=search):
                file = self.base / 'input'
                file.write_bytes(data)
                result = self.run_ex(4, str(file), search, replacement)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(pathlib.Path(str(file) + '.replace').read_bytes(), expected)
                self.assertEqual(file.read_bytes(), data)

    def test_replacement_errors(self):
        file = self.base / 'input-error'
        file.write_text('abc')
        input_directory = self.base / 'input-directory'
        input_directory.mkdir()
        for args in [(), (str(file), '', 'x'), (str(self.base / 'missing'), 'a', 'b'),
                     (str(input_directory), 'a', 'b')]:
            self.assertNotEqual(self.run_ex(4, *args).returncode, 0)
        pathlib.Path(str(file) + '.replace').mkdir()
        self.assertNotEqual(self.run_ex(4, str(file), 'a', 'b').returncode, 0)

    def test_harl_dispatch(self):
        output = self.harness(5, '''#include "Harl.hpp"
#include "Harl.hpp"
int main() { Harl h; h.complain("ERROR"); h.complain("unknown");
h.complain(""); h.complain("DEBUG"); }
''', ['Harl.cpp'])
        self.assertEqual(len(output.splitlines()), 2)
        self.assertIn('manager', output.splitlines()[0])
        self.assertIn('love', output.splitlines()[1])
        self.assertEqual(len(self.run_ex(5).stdout.splitlines()), 4)

    def test_filter(self):
        levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR']
        for i, level in enumerate(levels):
            output = self.run_ex(6, level)
            self.assertEqual(output.returncode, 0)
            headers = [line for line in output.stdout.splitlines() if line.startswith('[ ')]
            self.assertEqual(headers, ['[ %s ]' % item for item in levels[i:]])
        self.assertEqual(self.run_ex(6, 'unknown').stdout.strip(),
                         '[ Probably complaining about insignificant problems ]')
        self.assertNotEqual(self.run_ex(6).returncode, 0)
        self.assertNotEqual(self.run_ex(6, 'DEBUG', 'extra').returncode, 0)

    def test_make_incremental_and_headers(self):
        for i in range(7):
            directory = self.base / ('ex%02d' % i)
            binary = directory / NAMES[i]
            stamp = binary.stat().st_mtime_ns
            result = subprocess.run(['make'], cwd=directory, capture_output=True)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(stamp, binary.stat().st_mtime_ns)
        directory = self.base / 'ex00'
        header = directory / 'Zombie.hpp'
        header.write_text(header.read_text() + '\n')
        result = subprocess.run(['make', '-n'], cwd=directory, capture_output=True, text=True)
        self.assertIn('-c main.cpp', result.stdout)
        self.assertIn('-c Zombie.cpp', result.stdout)

    @unittest.skipUnless(shutil.which('leaks'), 'macOS leaks unavailable')
    def test_no_leaks(self):
        for i in [0, 1, 2, 3, 5, 6]:
            with self.subTest(exercise=i):
                args = ['DEBUG'] if i == 6 else []
                result = subprocess.run(['leaks', '--atExit', '--',
                    str(self.base / ('ex%02d' % i) / NAMES[i]), *args],
                    capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn('0 leaks for 0 total leaked bytes', result.stdout)
        file = self.base / 'leak-input'
        file.write_text('abc abc')
        result = subprocess.run(['leaks', '--atExit', '--',
            str(self.base / 'ex04' / NAMES[4]), str(file), 'abc', 'xyz'],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('0 leaks for 0 total leaked bytes', result.stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)
