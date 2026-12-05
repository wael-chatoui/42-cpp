#include "Dog.hpp"
#include <iostream>

Dog::Dog()
{
    type = "Dog";
    std::cout << "Dog constructed" << std::endl;
}
Dog::Dog(Dog const &other) : Animal(other)
{ std::cout << "Dog copied" << std::endl; }
Dog &Dog::operator=(Dog const &other)
{
    if (this != &other)
    {
        Animal::operator=(other);
    }
    return *this;
}
Dog::~Dog()
{

    std::cout << "Dog destroyed" << std::endl;
}
void Dog::makeSound() const { std::cout << "Woof!" << std::endl; }
