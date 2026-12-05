#include "Dog.hpp"
#include <iostream>

Dog::Dog() : _brain(new Brain())
{
    type = "Dog";
    std::cout << "Dog constructed" << std::endl;
}
Dog::Dog(Dog const &other) : Animal(other), _brain(new Brain(*other._brain))
{ std::cout << "Dog copied" << std::endl; }
Dog &Dog::operator=(Dog const &other)
{
    if (this != &other)
    {
        Animal::operator=(other);
        *_brain = *other._brain;
    }
    return *this;
}
Dog::~Dog()
{
    delete _brain;
    std::cout << "Dog destroyed" << std::endl;
}
void Dog::makeSound() const { std::cout << "Woof!" << std::endl; }
Brain *Dog::getBrain() { return _brain; }
Brain const *Dog::getBrain() const { return _brain; }
