#include "ClapTrap.hpp"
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
    return (0);
}
