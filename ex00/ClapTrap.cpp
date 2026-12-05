#include "ClapTrap.hpp"
#include <iostream>
#include <limits>

ClapTrap::ClapTrap(void)
    : _name("ClapTrap"), _hitPoints(10), _energyPoints(10), _attackDamage(0)
{
    std::cout << "ClapTrap " << _name << " constructed" << std::endl;
}

ClapTrap::ClapTrap(std::string const &name)
    : _name(name), _hitPoints(10), _energyPoints(10), _attackDamage(0)
{
    std::cout << "ClapTrap " << _name << " constructed" << std::endl;
}

ClapTrap::ClapTrap(ClapTrap const &other)
    : _name(other._name), _hitPoints(other._hitPoints),
      _energyPoints(other._energyPoints), _attackDamage(other._attackDamage)
{
    std::cout << "ClapTrap " << _name << " copy constructed" << std::endl;
}

ClapTrap &ClapTrap::operator=(ClapTrap const &other)
{
    if (this != &other)
    {
        _name = other._name;
        _hitPoints = other._hitPoints;
        _energyPoints = other._energyPoints;
        _attackDamage = other._attackDamage;
    }
    std::cout << "ClapTrap " << _name << " assigned" << std::endl;
    return (*this);
}

ClapTrap::~ClapTrap(void)
{
    std::cout << "ClapTrap " << _name << " destroyed" << std::endl;
}

bool ClapTrap::canAct(void) const
{
    if (_hitPoints == 0 || _energyPoints == 0)
    {
        std::cout << "ClapTrap " << _name
                  << " cannot act: no hit points or energy points" << std::endl;
        return (false);
    }
    return (true);
}

void ClapTrap::attack(std::string const &target)
{
    if (!canAct())
        return;
    --_energyPoints;
    std::cout << "ClapTrap " << _name << " attacks " << target << ", causing "
              << _attackDamage << " points of damage!" << std::endl;
}

void ClapTrap::takeDamage(unsigned int amount)
{
    if (amount >= _hitPoints)
        _hitPoints = 0;
    else
        _hitPoints -= amount;
    std::cout << "ClapTrap " << _name << " takes " << amount << " damage ("
              << _hitPoints << " hit points left)" << std::endl;
}

void ClapTrap::beRepaired(unsigned int amount)
{
    if (!canAct())
        return;
    unsigned int const maximum = std::numeric_limits<unsigned int>::max();
    unsigned int const restored = amount > maximum - _hitPoints
        ? maximum - _hitPoints : amount;
    _hitPoints += restored;
    --_energyPoints;
    std::cout << "ClapTrap " << _name << " repairs " << restored
              << " hit points (" << _hitPoints << " hit points left)" << std::endl;
}
