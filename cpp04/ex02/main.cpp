#include "Dog.hpp"
#include "Cat.hpp"
#include "WrongCat.hpp"
#include <cassert>
#include <iostream>

int main()
{
    Animal *animals[4];
    for (int i = 0; i < 4; ++i)
        if (i < 2) animals[i] = new Dog();
        else animals[i] = new Cat();
    for (int i = 0; i < 4; ++i)
    {
        animals[i]->makeSound();
        delete animals[i];
    }
    Dog dog;
    dog.getBrain()->setIdea(0, "play");
    Dog copy(dog);
    Dog assigned;
    assigned = dog;
    dog.getBrain()->setIdea(0, "sleep");
    assert(copy.getBrain() != dog.getBrain());
    assert(copy.getBrain()->getIdea(0) == "play");
    assert(assigned.getBrain()->getIdea(0) == "play");
    Cat cat;
    cat.getBrain()->setIdea(99, "hunt");
    Cat catCopy(cat);
    Cat catAssigned;
    catAssigned = cat;
    cat.getBrain()->setIdea(99, "rest");
    assert(catCopy.getBrain()->getIdea(99) == "hunt");
    assert(catAssigned.getBrain()->getIdea(99) == "hunt");
    WrongCat wrong;
    WrongAnimal const *base = &wrong;
    base->makeSound();
    wrong.makeSound();
    return 0;
}
