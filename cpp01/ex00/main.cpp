#include "Zombie.hpp"
#include <cstdlib>

int main(void) {
    Zombie *zombie = newZombie("Wael");
    zombie->announce();
    delete zombie;
    randomChump("Chump");
    return EXIT_SUCCESS;
}
