#!/usr/bin/env python3
"""Local CPP03 contract checks, run from any directory with Python 3."""
from pathlib import Path
import hashlib
import os
import subprocess
import tempfile
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
LOG = []
FLAGS = ['-Wall', '-Wextra', '-Werror', '-std=c++98', '-pedantic']
SANITIZERS = ['-fsanitize=address,undefined', '-fno-omit-frame-pointer']


def run(args, cwd=None, stdin=None):
    result = subprocess.run(args, cwd=cwd, input=stdin, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    LOG.append('$ ' + ' '.join(map(str, args)) + '\n' + result.stdout)
    if result.returncode:
        raise AssertionError('Command failed: ' + ' '.join(map(str, args)) + '\n' + result.stdout)
    return result.stdout


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print('PASS: ' + message)
    LOG.append('PASS: ' + message)


CLAP_TEST = r'''
#include "ClapTrap.hpp"
#include <limits>
int main()
{
    ClapTrap a("Energy");
    for (int i = 0; i < 10; ++i) a.attack("target");
    a.attack("eleventh");
    a.beRepaired(1);
    a.takeDamage(1);
    ClapTrap b("Dead");
    b.takeDamage(10);
    b.attack("dead target");
    b.beRepaired(10);
    b.takeDamage(std::numeric_limits<unsigned int>::max());
    ClapTrap c("Copy");
    c.takeDamage(3);
    c.attack("target");
    ClapTrap d(c);
    ClapTrap e;
    e = c;
    ClapTrap *self = &e;
    e = *self;
    c.takeDamage(7);
    d.beRepaired(1);
    e.beRepaired(1);
    ClapTrap f("Limit");
    f.beRepaired(std::numeric_limits<unsigned int>::max());
    f.beRepaired(1);
    f.takeDamage(std::numeric_limits<unsigned int>::max());
    return 0;
}
'''

PROBE = r'''
#include "ScavTrap.hpp"
FRAG_INCLUDE
DIAMOND_INCLUDE
#include <cassert>
#include <limits>
#include <sstream>
#include <iostream>

template <typename T> class Probe : public T
{
public:
    Probe(std::string const &name) : T(name) {}
    unsigned int hp() const { return this->_hitPoints; }
    unsigned int energy() const { return this->_energyPoints; }
    unsigned int damage() const { return this->_attackDamage; }
    std::string baseName() const { return ClapTrap::_name; }
};

template <typename T> void exercise(unsigned int hp, unsigned int energy,
                                   unsigned int damage)
{
    Probe<T> a("Original");
    assert(a.hp() == hp && a.energy() == energy && a.damage() == damage);
    a.takeDamage(1);
    a.attack("target");
    Probe<T> b(a);
    Probe<T> c("Destination");
    c = a;
    Probe<T> *self = &c;
    c = *self;
    assert(b.hp() == hp - 1 && c.hp() == hp - 1);
    assert(b.energy() == energy - 1 && c.energy() == energy - 1);
    assert(b.damage() == damage && c.damage() == damage);
    assert(b.baseName() == a.baseName() && c.baseName() == a.baseName());
    a.takeDamage(std::numeric_limits<unsigned int>::max());
    a.attack("dead target");
    a.beRepaired(100);
    assert(a.hp() == 0 && a.energy() == energy - 1);
    assert(b.hp() == hp - 1 && c.hp() == hp - 1);
    b.takeDamage(0);
    assert(b.hp() == hp - 1);
    b.beRepaired(0);
    assert(b.energy() == energy - 2 && b.hp() == hp - 1);
    b.beRepaired(std::numeric_limits<unsigned int>::max());
    assert(b.hp() == std::numeric_limits<unsigned int>::max());
    b.beRepaired(1);
    assert(b.hp() == std::numeric_limits<unsigned int>::max());
    for (unsigned int i = 0; i < energy - 1; ++i) c.attack("energy test");
    assert(c.energy() == 0);
    c.attack("empty target");
    c.beRepaired(1);
    assert(c.energy() == 0 && c.hp() == hp - 1);
    c.takeDamage(1);
    assert(c.hp() == hp - 2);
}

int main()
{
    exercise<ScavTrap>(100, 50, 20);
    FRAG_TEST
    DIAMOND_TEST
    return 0;
}
'''
DIAMOND = r'''
    DiamondTrap diamond("Ruby");
    ScavTrap *scav = &diamond;
    FragTrap *frag = &diamond;
    ClapTrap *left = scav;
    ClapTrap *right = frag;
    assert(left == right);
    std::ostringstream output;
    std::streambuf *saved = std::cout.rdbuf(output.rdbuf());
    diamond.whoAmI();
    diamond.attack("target");
    diamond.guardGate();
    diamond.highFivesGuys();
    DiamondTrap copy(diamond);
    DiamondTrap assigned("Other");
    assigned = diamond;
    copy.whoAmI();
    assigned.whoAmI();
    std::cout.rdbuf(saved);
    std::string text = output.str();
    std::string identity = "DiamondTrap Ruby, ClapTrap Ruby_clap_name";
    std::string::size_type pos = 0;
    int identities = 0;
    while ((pos = text.find(identity, pos)) != std::string::npos)
    { ++identities; pos += identity.size(); }
    assert(identities == 3);
    assert(text.find("ScavTrap Ruby_clap_name strikes target, causing 30") != std::string::npos);
    assert(text.find("Gate keeper") != std::string::npos);
    assert(text.find("high five") != std::string::npos);
'''


def main():
    LOG.append('CPP03 verification ' + datetime.now().astimezone().isoformat())
    LOG.append(run(['c++', '--version']))
    with tempfile.TemporaryDirectory(prefix='cpp03-tests-') as temp:
        temp = Path(temp)
        for number, name in enumerate(['claptrap', 'scavtrap', 'fragtrap', 'diamondtrap']):
            directory = ROOT / ('ex%02d' % number)
            run(['make', 'fclean'], directory)
            run(['make', '-j2'], directory)
            target = directory / name
            before = target.stat().st_mtime_ns
            run(['make'], directory)
            check(before == target.stat().st_mtime_ns, name + ': make does not relink')
            headers = sorted(directory.glob('*.hpp'))
            stamp = headers[0].stat()
            # macOS make compares whole seconds: age build artifacts first.
            for artifact in [target] + list((directory / 'obj').glob('*.o')):
                old = artifact.stat()
                os.utime(artifact, ns=(old.st_atime_ns, before - 5_000_000_000))
            os.utime(headers[0], None)
            rebuilt = run(['make'], directory)
            os.utime(headers[0], ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
            check('-c ' in rebuilt and '-o ' + name in rebuilt,
                  name + ': header dependency rebuilds objects and executable')
            output = run([str(target)])
            if number == 3:
                check(output.count('ClapTrap DiamondTrapOne_clap_name constructed\n') == 1,
                      'diamond: one ClapTrap construction for named instance')
                sequence = [output.index(line) for line in [
                    'DiamondTrap DiamondTrapOne destroyed',
                    'FragTrap DiamondTrapOne_clap_name destroyed',
                    'ScavTrap DiamondTrapOne_clap_name destroyed',
                    'ClapTrap DiamondTrapOne_clap_name destroyed']]
                check(sequence == sorted(sequence), 'diamond: reverse destruction chain')
            for header in headers:
                run(['c++'] + FLAGS + ['-I', str(directory), '-x', 'c++', '-fsyntax-only', '-'],
                    stdin='#include "' + header.name + '"\n#include "' + header.name + '"\n')
            check(True, name + ': independent guarded headers')
            sources = [str(path) for path in sorted(directory.glob('*.cpp')) if path.name != 'main.cpp']
            test = temp / ('probe%d.cpp' % number)
            if number == 0:
                code = CLAP_TEST
            else:
                code = PROBE.replace('FRAG_INCLUDE', '#include "FragTrap.hpp"' if number >= 2 else '')
                code = code.replace('DIAMOND_INCLUDE', '#include "DiamondTrap.hpp"' if number == 3 else '')
                code = code.replace('FRAG_TEST', 'exercise<FragTrap>(100, 100, 30);' if number >= 2 else '')
                code = code.replace('DIAMOND_TEST', 'exercise<DiamondTrap>(100, 50, 30);' + DIAMOND if number == 3 else '')
            test.write_text(code)
            probe = temp / ('probe%d' % number)
            run(['c++'] + FLAGS + SANITIZERS + ['-I', str(directory), str(test)] + sources + ['-o', str(probe)])
            output = run([str(probe)])
            if number == 0:
                check(output.count('ClapTrap Energy attacks target') == 10,
                      'clap: exactly ten successful attacks')
                check('attacks eleventh' not in output and 'ClapTrap Energy repairs' not in output,
                      'clap: no attack or repair with empty energy')
                check('ClapTrap Energy takes 1 damage (9 hit points left)' in output,
                      'clap: passive damage still applies without energy')
                check('attacks dead target' not in output and 'ClapTrap Dead repairs' not in output,
                      'clap: zero HP prevents attack and repair')
                check(output.count('ClapTrap Copy repairs 1 hit points (8 hit points left)') == 2,
                      'clap: copy and assignment preserve independent state')
                check('ClapTrap Limit repairs 0 hit points' in output,
                      'clap: repair saturates without unsigned wraparound')
            check(True, name + ': C++98 assertions and AddressSanitizer/UBSan pass')
            run(['make', 'clean'], directory)
            check(not (directory / 'obj').exists() and target.exists(), name + ': clean keeps executable')
            run(['make', 're'], directory)
            run(['make', 'fclean'], directory)
            check(not target.exists() and not (directory / 'obj').exists(), name + ': re and fclean pass')
    hashes = []
    for path in sorted(ROOT.glob('ex*/*')):
        if path.is_file() and (path.suffix in ('.cpp', '.hpp') or path.name == 'Makefile'):
            hashes.append(hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + str(path.relative_to(ROOT)))
    LOG.append('SHA256 verified sources:\n' + '\n'.join(hashes))
    print('All CPP03 checks passed.')


if __name__ == '__main__':
    try:
        main()
    finally:
        Path(__file__).with_name('CPP03_TEST_LOG.txt').write_text('\n'.join(LOG) + '\n')
