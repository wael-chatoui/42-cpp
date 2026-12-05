#include "Character.hpp"
#include "AMateria.hpp"

Character::Character() : _name("anonymous")
{ for (int i = 0; i < 4; ++i) _inventory[i] = 0; }
Character::Character(std::string const &name) : _name(name)
{ for (int i = 0; i < 4; ++i) _inventory[i] = 0; }
Character::Character(Character const &other) : _name(other._name)
{
    for (int i = 0; i < 4; ++i) _inventory[i] = 0;
    copyInventory(other);
}
void Character::clear()
{
    for (int i = 0; i < 4; ++i)
    {
        delete _inventory[i];
        _inventory[i] = 0;
    }
}
void Character::copyInventory(Character const &other)
{
    try
    {
        for (int i = 0; i < 4; ++i)
            if (other._inventory[i]) _inventory[i] = other._inventory[i]->clone();
    }
    catch (...) { clear(); throw; }
}
Character &Character::operator=(Character const &other)
{
    if (this != &other)
    {
        clear();
        _name = other._name;
        copyInventory(other);
    }
    return *this;
}
Character::~Character() { clear(); }
std::string const &Character::getName() const { return _name; }
void Character::equip(AMateria *m)
{
    if (!m) return;
    for (int i = 0; i < 4; ++i)
        if (_inventory[i] == m) return;
    for (int i = 0; i < 4; ++i)
        if (!_inventory[i]) { _inventory[i] = m; return; }
}
void Character::unequip(int idx)
{
    if (idx >= 0 && idx < 4) _inventory[idx] = 0;
}
void Character::use(int idx, ICharacter &target)
{
    if (idx >= 0 && idx < 4 && _inventory[idx]) _inventory[idx]->use(target);
}
