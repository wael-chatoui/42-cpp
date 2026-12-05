#ifndef SCAVTRAP_HPP
#define SCAVTRAP_HPP

#include "ClapTrap.hpp"

class ScavTrap : virtual public ClapTrap
{
    protected:
        enum { HitPoints = 100, EnergyPoints = 50, AttackDamage = 20 };

    public:
        ScavTrap(void);
        ScavTrap(std::string const &name);
        ScavTrap(ScavTrap const &other);
        ScavTrap &operator=(ScavTrap const &other);
        ~ScavTrap(void);
        void attack(std::string const &target);
        void guardGate(void);
};

#endif
