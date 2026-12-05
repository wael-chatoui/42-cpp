#include "FragTrap.hpp"
#include <iostream>

FragTrap::FragTrap(void) : ClapTrap("FragTrap")
{
    _hitPoints = HitPoints;
    _energyPoints = EnergyPoints;
    _attackDamage = AttackDamage;
    std::cout << "FragTrap " << _name << " constructed" << std::endl;
}

FragTrap::FragTrap(std::string const &name) : ClapTrap(name)
{
    _hitPoints = HitPoints;
    _energyPoints = EnergyPoints;
    _attackDamage = AttackDamage;
    std::cout << "FragTrap " << _name << " constructed" << std::endl;
}

FragTrap::FragTrap(FragTrap const &other) : ClapTrap(other)
{
    std::cout << "FragTrap " << _name << " copy constructed" << std::endl;
}

FragTrap &FragTrap::operator=(FragTrap const &other)
{
    if (this != &other)
        ClapTrap::operator=(other);
    std::cout << "FragTrap " << _name << " assigned" << std::endl;
    return (*this);
}

FragTrap::~FragTrap(void)
{
    std::cout << "FragTrap " << _name << " destroyed" << std::endl;
}

void FragTrap::highFivesGuys(void)
{
    std::cout << "FragTrap " << _name << " requests a positive high five!" << std::endl;
}
