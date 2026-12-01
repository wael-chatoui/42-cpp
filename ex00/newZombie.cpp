#include "Zombie.hpp"

Zombie *newZombie(std::string name) {
    Zombie *zombie = new Zombie;
    try {
        zombie->setName(name);
    } catch (...) {
        delete zombie;
        throw;
    }
    return zombie;
}
