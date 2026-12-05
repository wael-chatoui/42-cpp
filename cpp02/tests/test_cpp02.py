#!/usr/bin/env python3
"""Build CPP02 and check its public interfaces without altering submission mains."""
from pathlib import Path
import hashlib
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT
FLAGS = ['-Wall', '-Wextra', '-Werror', '-std=c++98', '-pedantic-errors']


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, text=True, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout


def harness(exercise, source):
    folder = MODULE / exercise
    with tempfile.TemporaryDirectory(prefix='cpp02-test-') as tmp:
        main = Path(tmp) / 'test.cpp'
        main.write_text(source)
        binary = Path(tmp) / 'test'
        sources = [str(folder / 'Fixed.cpp')]
        if exercise == 'ex03':
            sources += [str(folder / 'Point.cpp'), str(folder / 'bsp.cpp')]
        run(['c++'] + FLAGS + ['-fsanitize=address,undefined',
            '-fno-omit-frame-pointer', '-I', str(folder), str(main)] + sources
            + ['-o', str(binary)])
        run([str(binary)])


COMMON = '''
#include "Fixed.hpp"
#include <cassert>
#include <climits>
#include <sstream>
int main(void) {
    Fixed a;
    assert(a.getRawBits() == 0);
    a.setRawBits(-513);
    Fixed b(a);
    Fixed c;
    assert(&(c = b) == &c);
    assert(c.getRawBits() == -513 && b.getRawBits() == -513);
    a.setRawBits(42);
    assert(b.getRawBits() == -513);
    Fixed &alias = c;
    c = alias;
    assert(c.getRawBits() == -513);
    a.setRawBits(INT_MAX);
    assert(a.getRawBits() == INT_MAX);
    a.setRawBits(INT_MIN);
    assert(a.getRawBits() == INT_MIN);
'''
CONVERSIONS = '''
    assert(Fixed(10).getRawBits() == 2560);
    assert(Fixed(-10).getRawBits() == -2560);
    assert(Fixed(42.42f).getRawBits() == 10860);
    assert(Fixed(0.001953125f).getRawBits() == 1);
    assert(Fixed(-0.001953125f).getRawBits() == -1);
    assert(Fixed(0.001f).getRawBits() == 0);
    assert(Fixed(-2.75f).toInt() == -2);
    assert(Fixed(2.75f).toInt() == 2);
    assert(Fixed(-2.75f).toFloat() == -2.75f);
    std::ostringstream stream;
    stream << Fixed(1.5f) << " / " << Fixed(-2);
    assert(stream.str() == "1.5 / -2");
'''
OPERATORS = '''
    Fixed small(-1.5f), large(2.25f), equal(-1.5f);
    assert(small < large && large > small);
    assert(small <= equal && small >= equal && small == equal);
    assert(small != large);
    assert(!(small > large) && !(large < small));
    assert(!(large <= small) && !(small >= large));
    assert(!(small == large) && !(small != equal));
    assert(small + large == Fixed(0.75f));
    assert(small - large == Fixed(-3.75f));
    assert(small * large == Fixed(-3.375f));
    assert(small / Fixed(2) == Fixed(-0.75f));
    assert(Fixed(1) / Fixed(3) == Fixed(0.33203125f));
    assert(Fixed(0) * large == Fixed(0));
    assert(Fixed(0) / large == Fixed(0));
    Fixed count;
    assert(&(++count) == &count && count.getRawBits() == 1);
    assert(count++.getRawBits() == 1 && count.getRawBits() == 2);
    assert(&(--count) == &count && count.getRawBits() == 1);
    assert(count--.getRawBits() == 1 && count.getRawBits() == 0);
    --count;
    assert(count.getRawBits() == -1);
    assert(&Fixed::min(small, large) == &small);
    assert(&Fixed::max(small, large) == &large);
    assert(&Fixed::min(large, small) == &small);
    assert(&Fixed::max(large, small) == &large);
    assert(&Fixed::min(small, equal) == &small);
    assert(&Fixed::max(small, equal) == &small);
    Fixed::min(small, large).setRawBits(-512);
    assert(small == Fixed(-2));
    Fixed const x(-1), y(2), z(-1);
    assert(&Fixed::min(x, y) == &x && &Fixed::max(x, y) == &y);
    assert(&Fixed::min(y, x) == &x && &Fixed::max(y, x) == &y);
    assert(&Fixed::min(x, z) == &x && &Fixed::max(x, z) == &x);
'''


def orientation(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


def geometry():
    source = '''#include "Point.hpp"
#include <cassert>
int main(void) {
Point origin;
assert(origin.getX() == Fixed(0) && origin.getY() == Fixed(0));
Point initial(1.25f, -2.5f), copy(initial), assigned;
assert(copy.getX() == initial.getX() && copy.getY() == initial.getY());
assert(&(assigned = initial) == &assigned);
assert(assigned.getX() == Fixed(0) && assigned.getY() == Fixed(0));
'''
    triangles = [((0,0),(16,0),(0,16)), ((-8,-4),(8,4),(-4,12)),
                 ((0,0),(4,4),(8,8)), ((1,1),(1,1),(8,4)),
                 ((0,0),(0,1),(1,0))]
    count = 0
    for vertices in triangles:
        for winding in [vertices, tuple(reversed(vertices))]:
            for x in range(-8, 21, 2):
                for y in range(-8, 21, 2):
                    point = (x, y)
                    sides = [orientation(winding[i], winding[(i+1)%3], point)
                             for i in range(3)]
                    inside = all(s > 0 for s in sides) or all(s < 0 for s in sides)
                    args = ', '.join('Point(%sf, %sf)' % (a/4, b/4)
                                     for a,b in (*winding, point))
                    source += 'assert(%sbsp(%s));\n' % ('' if inside else '!', args)
                    count += 1
    source += '''assert(bsp(Point(0,0), Point(1,0), Point(0,1),
                         Point(0.00390625f, 0.00390625f)));
assert(!bsp(Point(0,0), Point(1,0), Point(0,1), Point(0.001f, 0.001f)));
return 0; }'''
    return source, count + 2


def main():
    print(run(['c++', '--version']).splitlines()[0])
    print('Flags:', ' '.join(FLAGS), '+ AddressSanitizer + UndefinedBehaviorSanitizer')
    for i in range(4):
        ex = 'ex%02d' % i
        folder = MODULE / ex
        run(['make', 're'], folder)
        binary = folder / ('bsp' if i == 3 else 'fixed')
        output = run([str(binary)])
        if i == 0:
            assert [line for line in output.splitlines() if line == '0'] == ['0']*3
        elif i == 1:
            for line in ['a is 1234.43', 'b is 10', 'c is 42.4219',
                         'd is 10', 'a is 1234 as integer', 'c is 42 as integer']:
                assert line in output.splitlines(), line
        elif i == 2:
            assert output.splitlines() == ['0', '0.00390625', '0.00390625',
                '0.00390625', '0.0078125', '10.1016', '10.1016']
        else:
            assert output.strip() == 'BSP tests passed'
        before = binary.stat().st_mtime_ns
        run(['make'], folder)
        assert binary.stat().st_mtime_ns == before, 'unnecessary relink'
        # A newer header must cause recompilation through generated dependencies.
        header = folder / 'Fixed.hpp'
        times = (header.stat().st_atime_ns, header.stat().st_mtime_ns)
        try:
            os.utime(header, ns=(times[0], max(before, times[1]) + 1_000_000_000))
            dry_run = run(['make', '-n'], folder)
            assert '-c Fixed.cpp' in dry_run and '-c main.cpp' in dry_run
        finally:
            os.utime(header, ns=times)
        if i < 3:
            harness(ex, COMMON + (CONVERSIONS if i else '')
                    + (OPERATORS if i == 2 else '') + '\nreturn 0; }')
        else:
            source, count = geometry()
            harness(ex, source)
            print('BSP integer-oracle cases:', count)
        # Each header can compile independently and tolerate repeated inclusion.
        for name in ['Fixed.hpp'] + (['Point.hpp'] if i == 3 else []):
            harness(ex, '#include "%s"\n#include "%s"\nint main() {}' % (name, name))
        run(['make', 'fclean'], folder)
        assert not binary.exists() and not (folder/'obj').exists()
        print(ex + ': build, sample, assertions, sanitizers, headers, Makefile OK')
    digest = hashlib.sha256()
    for path in sorted(MODULE.glob('ex*/*')):
        if path.is_file() and (path.suffix in ('.cpp', '.hpp') or path.name == 'Makefile'):
            digest.update(str(path.relative_to(MODULE)).encode() + b'\0' + path.read_bytes())
    print('CPP02 source SHA256:', digest.hexdigest())
    print('PASS: CPP02 exercises 00-03; binaries cleaned')


if __name__ == '__main__':
    main()
