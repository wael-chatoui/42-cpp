#include "DiamondTrap.hpp"
#include <iostream>

DiamondTrap::DiamondTrap(void)
    : ClapTrap("DiamondTrap_clap_name"), ScavTrap("DiamondTrap"),
      FragTrap("DiamondTrap"), _name("DiamondTrap")
{
    _hitPoints = FragTrap::HitPoints;
    _energyPoints = ScavTrap::EnergyPoints;
    _attackDamage = FragTrap::AttackDamage;
    std::cout << "DiamondTrap " << _name << " constructed" << std::endl;
}

DiamondTrap::DiamondTrap(std::string const &name)
    : ClapTrap(name + "_clap_name"), ScavTrap(name), FragTrap(name), _name(name)
{
    _hitPoints = FragTrap::HitPoints;
    _energyPoints = ScavTrap::EnergyPoints;
    _attackDamage = FragTrap::AttackDamage;
    std::cout << "DiamondTrap " << _name << " constructed" << std::endl;
}

DiamondTrap::DiamondTrap(DiamondTrap const &other)
    : ClapTrap(other), ScavTrap(other), FragTrap(other), _name(other._name)
{
    std::cout << "DiamondTrap " << _name << " copy constructed" << std::endl;
}

DiamondTrap &DiamondTrap::operator=(DiamondTrap const &other)
{
    if (this != &other)
    {
        ClapTrap::operator=(other);
        _name = other._name;
    }
    std::cout << "DiamondTrap " << _name << " assigned" << std::endl;
    return (*this);
}

DiamondTrap::~DiamondTrap(void)
{
    std::cout << "DiamondTrap " << _name << " destroyed" << std::endl;
}

void DiamondTrap::whoAmI(void)
{
    std::cout << "DiamondTrap " << _name << ", ClapTrap "
              << ClapTrap::_name << std::endl;
}
