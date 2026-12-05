#include "ScavTrap.hpp"
#include <iostream>

ScavTrap::ScavTrap(void) : ClapTrap("ScavTrap")
{
    _hitPoints = HitPoints;
    _energyPoints = EnergyPoints;
    _attackDamage = AttackDamage;
    std::cout << "ScavTrap " << _name << " constructed" << std::endl;
}

ScavTrap::ScavTrap(std::string const &name) : ClapTrap(name)
{
    _hitPoints = HitPoints;
    _energyPoints = EnergyPoints;
    _attackDamage = AttackDamage;
    std::cout << "ScavTrap " << _name << " constructed" << std::endl;
}

ScavTrap::ScavTrap(ScavTrap const &other) : ClapTrap(other)
{
    std::cout << "ScavTrap " << _name << " copy constructed" << std::endl;
}

ScavTrap &ScavTrap::operator=(ScavTrap const &other)
{
    if (this != &other)
        ClapTrap::operator=(other);
    std::cout << "ScavTrap " << _name << " assigned" << std::endl;
    return (*this);
}

ScavTrap::~ScavTrap(void)
{
    std::cout << "ScavTrap " << _name << " destroyed" << std::endl;
}

void ScavTrap::attack(std::string const &target)
{
    if (!canAct())
        return;
    --_energyPoints;
    std::cout << "ScavTrap " << _name << " strikes " << target << ", causing "
              << _attackDamage << " points of damage!" << std::endl;
}

void ScavTrap::guardGate(void)
{
    std::cout << "ScavTrap " << _name << " is now in Gate keeper mode!" << std::endl;
}
