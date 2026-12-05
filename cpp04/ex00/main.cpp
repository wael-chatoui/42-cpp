#include "Dog.hpp"
#include "Cat.hpp"
#include "WrongCat.hpp"
#include <cassert>
#include <iostream>

int main()
{
    Animal const *animals[3] = {new Animal(), new Dog(), new Cat()};
    for (int i = 0; i < 3; ++i)
    {
        std::cout << animals[i]->getType() << std::endl;
        animals[i]->makeSound();
        delete animals[i];
    }
    Dog dog;
    Dog copy(dog);
    Dog assigned;
    assigned = dog;
    copy.makeSound();
    assigned.makeSound();
    WrongCat wrong;
    WrongAnimal const *base = &wrong;
    base->makeSound();
    wrong.makeSound();
    return 0;
}
