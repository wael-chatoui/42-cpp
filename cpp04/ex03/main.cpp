#include "MateriaSource.hpp"
#include "Character.hpp"
#include "Ice.hpp"
#include "Cure.hpp"
#include <cassert>

int main()
{
    IMateriaSource *src = new MateriaSource();
    src->learnMateria(new Ice());
    src->learnMateria(new Cure());
    ICharacter *me = new Character("me");
    AMateria *ice = src->createMateria("ice");
    me->equip(ice);
    me->equip(src->createMateria("cure"));
    ICharacter *bob = new Character("bob");
    me->use(0, *bob);
    me->use(1, *bob);
    Character copy(*static_cast<Character *>(me));
    Character assigned("old");
    assigned.equip(new Cure());
    assigned = copy;
    me->unequip(0);
    delete ice;
    // The copies keep their own Materias after the original is removed.
    copy.use(0, *bob);
    assigned.use(1, *bob);
    me->use(-1, *bob);
    me->use(4, *bob);
    me->unequip(4);
    me->equip(0);
    assert(src->createMateria("unknown") == 0);
    delete bob;
    delete me;
    delete src;
    return 0;
}
