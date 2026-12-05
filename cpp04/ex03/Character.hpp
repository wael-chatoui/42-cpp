#ifndef CHARACTER_HPP
#define CHARACTER_HPP

#include "ICharacter.hpp"

class Character : public ICharacter
{
private:
    std::string _name;
    AMateria *_inventory[4];
    void clear();
    void copyInventory(Character const &other);
public:
    Character();
    Character(std::string const &name);
    Character(Character const &other);
    Character &operator=(Character const &other);
    virtual ~Character();
    virtual std::string const &getName() const;
    // Takes ownership only when a free slot accepts m. Never equip the same
    // pointer in two characters. On rejection the caller keeps ownership.
    virtual void equip(AMateria *m);
    // Relinquishes ownership: caller must save the pointer and delete/re-equip it.
    virtual void unequip(int idx);
    virtual void use(int idx, ICharacter &target);
};

#endif
