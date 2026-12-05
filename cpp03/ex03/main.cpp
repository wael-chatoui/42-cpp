#include "ClapTrap.hpp"
#include "ScavTrap.hpp"
#include "FragTrap.hpp"
#include "DiamondTrap.hpp"
#include <iostream>
#include <limits>

int main(void)
{
    std::cout << "=== ClapTrap: energy, damage and repairs ===" << std::endl;
    ClapTrap clap("Clappy");
    clap.attack("training dummy");
    clap.takeDamage(4);
    clap.beRepaired(2);
    ClapTrap copy(clap);
    ClapTrap assigned;
    assigned = clap;
    clap.takeDamage(100);
    clap.attack("training dummy");
    clap.beRepaired(10);
    copy.attack("independent copy");
    for (int i = 0; i < 9; ++i)
        assigned.attack("energy test");
    assigned.beRepaired(1);
    ClapTrap limits("Limits");
    limits.beRepaired(std::numeric_limits<unsigned int>::max());
    limits.takeDamage(std::numeric_limits<unsigned int>::max());

    std::cout << "=== ScavTrap: construction and copies ===" << std::endl;
    ScavTrap scavtrap("ScavTrapOne");
    scavtrap.attack("training dummy");
    scavtrap.guardGate();
    ScavTrap scavtrapCopy(scavtrap);
    ScavTrap scavtrapAssigned;
    scavtrapAssigned = scavtrap;
    scavtrap.takeDamage(100);
    scavtrap.attack("after knockout");
    scavtrapCopy.attack("independent copy");

    std::cout << "=== FragTrap: construction and copies ===" << std::endl;
    FragTrap fragtrap("FragTrapOne");
    fragtrap.attack("training dummy");
    fragtrap.highFivesGuys();
    FragTrap fragtrapCopy(fragtrap);
    FragTrap fragtrapAssigned;
    fragtrapAssigned = fragtrap;
    fragtrap.takeDamage(100);
    fragtrap.attack("after knockout");
    fragtrapCopy.attack("independent copy");

    std::cout << "=== DiamondTrap: construction and copies ===" << std::endl;
    DiamondTrap diamondtrap("DiamondTrapOne");
    diamondtrap.attack("training dummy");
    diamondtrap.guardGate();
    diamondtrap.highFivesGuys();
    diamondtrap.whoAmI();
    DiamondTrap diamondtrapCopy(diamondtrap);
    DiamondTrap diamondtrapAssigned;
    diamondtrapAssigned = diamondtrap;
    diamondtrap.takeDamage(100);
    diamondtrap.attack("after knockout");
    diamondtrapCopy.attack("independent copy");
    diamondtrapCopy.whoAmI();
    diamondtrapAssigned.whoAmI();
    return (0);
}
