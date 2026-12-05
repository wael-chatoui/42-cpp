#!/usr/bin/env python3
"""CPP04 local contract checks. No external service or submission."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import tempfile
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
LOG = []
FLAGS = ['-Wall', '-Wextra', '-Werror', '-std=c++98', '-pedantic']
SAN = ['-fsanitize=address,undefined', '-fno-omit-frame-pointer']
LEAKS = shutil.which('leaks')


def run(args, cwd=None, stdin=None, expect=0):
    p = subprocess.run(list(map(str, args)), cwd=cwd, input=stdin, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    LOG.append('$ ' + ' '.join(map(str, args)) + '\n' + p.stdout)
    if (expect == 0 and p.returncode != 0) or (expect != 0 and p.returncode == 0):
        raise AssertionError('Unexpected exit %d: %s\n%s' % (p.returncode, args, p.stdout))
    return p.stdout


def check(ok, message):
    if not ok:
        raise AssertionError(message)
    print('PASS: ' + message)
    LOG.append('PASS: ' + message)


def check_leaks(binary, message):
    if LEAKS is None:
        skipped = 'SKIP: ' + message + ' (leaks tool unavailable; ASan/UBSan still required)'
        print(skipped)
        LOG.append(skipped)
        return
    output = run([LEAKS, '--atExit', '--', binary])
    check('0 leaks for 0 total leaked bytes' in output, message)


ANIMALS = r'''
#include "Dog.hpp"
#include "Cat.hpp"
#include "WrongCat.hpp"
#include <cassert>
#include <iostream>
#include <sstream>
BRAIN_INCLUDE

template <typename T> void copies()
{
    T a;
    T b(a);
    T c;
    c = a;
    T *self = &c;
    c = *self;
    assert(a.getType() == b.getType() && a.getType() == c.getType());
}
BRAIN_FUNCTION
int main()
{
    std::ostringstream text;
    std::streambuf *saved = std::cout.rdbuf(text.rdbuf());
    Animal const *dog = new Dog();
    Animal const *cat = new Cat();
    assert(dog->getType() == "Dog" && cat->getType() == "Cat");
    dog->makeSound(); cat->makeSound();
    delete dog; delete cat;
    WrongCat wrong;
    WrongAnimal const *base = &wrong;
    base->makeSound(); wrong.makeSound();
    copies<Dog>(); copies<Cat>(); copies<WrongCat>();
    BRAIN_TEST
    std::cout.rdbuf(saved);
    std::string out = text.str();
    assert(out.find("Woof!\n") != std::string::npos);
    assert(out.find("Meow!\n") != std::string::npos);
    assert(out.find("WrongAnimal sound\nWrong meow!\n") != std::string::npos);
    assert(out.find("Dog destroyed\nAnimal destroyed") != std::string::npos);
    assert(out.find("Cat destroyed\nAnimal destroyed") != std::string::npos);
    return 0;
}
'''
BRAIN = r'''
template <typename T> void brainCopies()
{
    T *original = new T();
    for (unsigned int i = 0; i < 100; ++i)
        original->getBrain()->setIdea(i, "original");
    T copy(*original);
    T assigned;
    assigned.getBrain()->setIdea(99, "old destination");
    assigned = *original;
    T *self = &assigned;
    assigned = *self;
    assert(copy.getBrain() != original->getBrain());
    assert(assigned.getBrain() != original->getBrain());
    assert(copy.getBrain() != assigned.getBrain());
    original->getBrain()->setIdea(0, "changed");
    delete original;
    for (unsigned int i = 0; i < 100; ++i)
    {
        assert(copy.getBrain()->getIdea(i) == "original");
        assert(assigned.getBrain()->getIdea(i) == "original");
    }
    copy.getBrain()->setIdea(99, "copy changed");
    T const &constant = assigned;
    assert(constant.getBrain()->getIdea(99) == "original");
    bool caught = false;
    try { assigned.getBrain()->setIdea(100, "bad"); }
    catch (std::out_of_range const &) { caught = true; }
    assert(caught);
    caught = false;
    try { constant.getBrain()->getIdea(100); }
    catch (std::out_of_range const &) { caught = true; }
    assert(caught);
    Brain a;
    a.setIdea(0, "brain");
    Brain b(a), c;
    c = a;
    a.setIdea(0, "changed");
    assert(b.getIdea(0) == "brain" && c.getIdea(0) == "brain");
}
'''
MATERIA = r'''
#include "Character.hpp"
#include "MateriaSource.hpp"
#include "Ice.hpp"
#include "Cure.hpp"
#include <cassert>
#include <sstream>
#include <iostream>
#include <stdexcept>

class Counted : public AMateria
{
public:
    static int alive;
    static int calls;
    static int last;
    static int clonesBeforeThrow;
    int state;
    Counted() : AMateria("counted"), state(0) { ++alive; }
    Counted(Counted const &other) : AMateria(other), state(other.state) { ++alive; }
    Counted &operator=(Counted const &other)
    { AMateria::operator=(other); state = other.state; return *this; }
    virtual ~Counted() { --alive; }
    virtual AMateria *clone() const
    {
        if (clonesBeforeThrow == 0) throw std::runtime_error("clone failure");
        if (clonesBeforeThrow > 0) --clonesBeforeThrow;
        return new Counted(*this);
    }
    virtual void use(ICharacter &target) { (void)target; last = ++state; ++calls; }
};
int Counted::alive = 0;
int Counted::calls = 0;
int Counted::last = 0;
int Counted::clonesBeforeThrow = -1;

int main()
{
    Character target("bob");
    {
        Character a("original");
        a.equip(0);
        a.use(-1, target); a.use(4, target); a.use(0, target);
        a.unequip(-1); a.unequip(4); a.unequip(0);
        Counted *saved = new Counted();
        a.equip(saved); a.equip(saved); // same pointer must not occupy two slots
        a.equip(new Counted()); a.equip(new Counted()); a.equip(new Counted());
        Counted *rejected = new Counted();
        a.equip(rejected); delete rejected;
        assert(Counted::alive == 4);
        for (int i = 0; i < 4; ++i) a.use(i, target);
        assert(Counted::calls == 4);
        Character copy(a);
        Character assigned("destination");
        assigned.equip(new Counted());
        assigned = a;
        Character *self = &assigned; assigned = *self;
        assert(assigned.getName() == "original");
        assert(Counted::alive == 12);
        a.use(0, target); assert(Counted::last == 2);
        a.unequip(0); assert(Counted::alive == 12);
        delete saved; assert(Counted::alive == 11);
        copy.use(0, target); assert(Counted::last == 2);
        assigned.use(0, target); assert(Counted::last == 2);
        a.equip(new Counted());
        a.use(0, target); assert(Counted::last == 1); // first empty slot
        int before = Counted::alive;
        Counted::clonesBeforeThrow = 1;
        bool caught = false;
        try { Character broken(a); }
        catch (std::runtime_error const &) { caught = true; }
        assert(caught && Counted::alive == before);
        Counted::clonesBeforeThrow = 1;
        caught = false;
        try { assigned = a; }
        catch (std::runtime_error const &) { caught = true; }
        assert(caught && Counted::alive == before - 4);
        Counted::clonesBeforeThrow = -1;
        assigned = copy;
    }
    assert(Counted::alive == 0);
    {
        MateriaSource source;
        source.learnMateria(0);
        assert(source.createMateria("counted") == 0);
        for (int i = 0; i < 4; ++i) source.learnMateria(new Counted());
        assert(Counted::alive == 4);
        source.learnMateria(new Counted()); // full source still consumes prototype
        assert(Counted::alive == 4);
        assert(source.createMateria("unknown") == 0);
        MateriaSource copy(source), assigned;
        assigned.learnMateria(new Counted());
        assigned = source;
        MateriaSource *self = &assigned; assigned = *self;
        assert(Counted::alive == 12);
        AMateria *one = source.createMateria("counted");
        AMateria *two = copy.createMateria("counted");
        AMateria *three = assigned.createMateria("counted");
        assert(one != two && two != three && one != three);
        one->use(target); one->use(target); assert(Counted::last == 2);
        two->use(target); assert(Counted::last == 1);
        delete one; delete two; delete three;
        int before = Counted::alive;
        Counted::clonesBeforeThrow = 1;
        bool caught = false;
        try { MateriaSource broken(source); }
        catch (std::runtime_error const &) { caught = true; }
        assert(caught && Counted::alive == before);
        Counted::clonesBeforeThrow = 0;
        caught = false;
        try { assigned = source; }
        catch (std::runtime_error const &) { caught = true; }
        assert(caught && Counted::alive == before - 4);
        Counted::clonesBeforeThrow = 0;
        MateriaSource empty;
        caught = false;
        try { empty.learnMateria(new Counted()); }
        catch (std::runtime_error const &) { caught = true; }
        assert(caught && Counted::alive == before - 4);
        Counted::clonesBeforeThrow = -1;
    }
    assert(Counted::alive == 0);
    Ice ice;
    Cure cure;
    AMateria &base = ice;
    base = cure;
    assert(ice.getType() == "ice");
    AMateria *ic = ice.clone(), *cu = cure.clone();
    assert(ic->getType() == "ice" && cu->getType() == "cure");
    std::ostringstream text;
    std::streambuf *saved = std::cout.rdbuf(text.rdbuf());
    ic->use(target); cu->use(target);
    std::cout.rdbuf(saved);
    assert(text.str() == "* shoots an ice bolt at bob *\n* heals bob's wounds *\n");
    delete ic; delete cu;
    return 0;
}
'''


def main():
    LOG.append('CPP04 verification ' + datetime.now().astimezone().isoformat())
    run(['c++', '--version'])
    with tempfile.TemporaryDirectory(prefix='cpp04-tests-') as tmp:
        tmp = Path(tmp)
        for number in range(4):
            d = ROOT / ('ex%02d' % number)
            name = 'materia' if number == 3 else 'animals'
            run(['make', 'fclean'], d)
            run(['make', '-j2'], d)
            target = d / name
            before = target.stat().st_mtime_ns
            run(['make'], d)
            check(target.stat().st_mtime_ns == before, str(d.name) + ': no relink')
            headers = sorted(d.glob('*.hpp'))
            header = headers[0]
            stamp = header.stat()
            for artifact in [target] + list((d / 'obj').glob('*.o')):
                old = artifact.stat()
                os.utime(artifact, ns=(old.st_atime_ns, before - 5_000_000_000))
            os.utime(header, None)
            rebuilt = run(['make'], d)
            os.utime(header, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
            check('-c ' in rebuilt and '-o ' + name in rebuilt, d.name + ': header dependencies')
            run([target])
            check_leaks(target, d.name + ': leaks main reports zero')
            for h in headers:
                run(['c++'] + FLAGS + ['-I', d, '-x', 'c++', '-fsyntax-only', '-'],
                    stdin='#include "' + h.name + '"\n#include "' + h.name + '"\n')
            check(True, d.name + ': independent headers')
            sources = [p for p in sorted(d.glob('*.cpp')) if p.name != 'main.cpp']
            code = MATERIA if number == 3 else ANIMALS.replace('BRAIN_INCLUDE', '#include <stdexcept>' if number else '').replace('BRAIN_FUNCTION', BRAIN if number else '').replace('BRAIN_TEST', 'brainCopies<Dog>(); brainCopies<Cat>();' if number else '')
            probe = tmp / ('probe%d.cpp' % number)
            probe.write_text(code)
            for sanitize in [True, False]:
                binary = tmp / ('probe%d-%s' % (number, sanitize))
                run(['c++'] + FLAGS + (SAN if sanitize else []) + ['-I', d, probe] + sources + ['-o', binary])
                run([binary])
                if not sanitize:
                    check_leaks(binary, d.name + ': leaks contract probe reports zero')
            main_binary = tmp / ('main%d-san' % number)
            run(['c++'] + FLAGS + SAN + list(sorted(d.glob('*.cpp'))) + ['-o', main_binary])
            run([main_binary])
            check(True, d.name + ': main and contract probes pass C++98, ASan/UBSan')
            if number == 2:
                out = run(['c++'] + FLAGS + ['-I', d, '-x', 'c++', '-fsyntax-only', '-'],
                          stdin='#include "Animal.hpp"\nint main() { Animal impossible; }\n', expect=1)
                check('abstract' in out, 'ex02: Animal cannot be instantiated')
            if number == 3:
                for cls in ['AMateria', 'ICharacter', 'IMateriaSource']:
                    out = run(['c++'] + FLAGS + ['-I', d, '-x', 'c++', '-fsyntax-only', '-'],
                              stdin='#include "' + cls + '.hpp"\nint main() { ' + cls + ' impossible; }\n', expect=1)
                    check('abstract' in out, cls + ': abstract interface')
            run(['make', 'clean'], d)
            check(not (d/'obj').exists() and target.exists(), d.name + ': clean keeps executable')
            run(['make', 're'], d)
            run(['make', 'fclean'], d)
            check(not target.exists() and not (d/'obj').exists(), d.name + ': re/fclean')
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + str(p.relative_to(ROOT))
              for p in sorted(ROOT.glob('ex*/*')) if p.is_file() and (p.suffix in ('.cpp', '.hpp') or p.name == 'Makefile')]
    hashes.append(hashlib.sha256(Path(__file__).read_bytes()).hexdigest() + '  tests/test_cpp04.py')
    LOG.append('SHA256 verified sources:\n' + '\n'.join(hashes))
    print('All CPP04 checks passed.')


if __name__ == '__main__':
    try:
        main()
    finally:
        Path(__file__).with_name('CPP04_TEST_LOG.txt').write_text('\n'.join(LOG) + '\n')
