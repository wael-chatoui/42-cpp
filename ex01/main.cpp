#include "Zombie.hpp"

int main(void) {
    const int count = 3;
    Zombie *horde = zombieHorde(count, "Wael");
    for (int i = 0; i < count; ++i)
        horde[i].announce();
    delete [] horde;
    return 0;
}
