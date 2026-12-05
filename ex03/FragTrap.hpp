#ifndef FRAGTRAP_HPP
#define FRAGTRAP_HPP

#include "ClapTrap.hpp"

class FragTrap : virtual public ClapTrap
{
    protected:
        enum { HitPoints = 100, EnergyPoints = 100, AttackDamage = 30 };

    public:
        FragTrap(void);
        FragTrap(std::string const &name);
        FragTrap(FragTrap const &other);
        FragTrap &operator=(FragTrap const &other);
        ~FragTrap(void);
        void highFivesGuys(void);
};

#endif
