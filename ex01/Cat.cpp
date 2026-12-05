#include "Cat.hpp"
#include <iostream>

Cat::Cat() : _brain(new Brain())
{
    type = "Cat";
    std::cout << "Cat constructed" << std::endl;
}
Cat::Cat(Cat const &other) : Animal(other), _brain(new Brain(*other._brain))
{ std::cout << "Cat copied" << std::endl; }
Cat &Cat::operator=(Cat const &other)
{
    if (this != &other)
    {
        Animal::operator=(other);
        *_brain = *other._brain;
    }
    return *this;
}
Cat::~Cat()
{
    delete _brain;
    std::cout << "Cat destroyed" << std::endl;
}
void Cat::makeSound() const { std::cout << "Meow!" << std::endl; }
Brain *Cat::getBrain() { return _brain; }
Brain const *Cat::getBrain() const { return _brain; }
