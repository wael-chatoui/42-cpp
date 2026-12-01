#include "Zombie.hpp"
#include <iostream>

Zombie::~Zombie() {
    std::cout << name << ": destroyed" << std::endl;
}
void Zombie::setName(std::string str) {
    name = str;
}
std::string Zombie::getName(void) {
    return name;
}
void Zombie::announce(void) {
    std::cout << name << ": BraiiiiiiinnnzzzZ..." << std::endl;
}
