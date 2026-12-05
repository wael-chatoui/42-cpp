#include "Cat.hpp"
#include <iostream>

Cat::Cat()
{
    type = "Cat";
    std::cout << "Cat constructed" << std::endl;
}
Cat::Cat(Cat const &other) : Animal(other)
{ std::cout << "Cat copied" << std::endl; }
Cat &Cat::operator=(Cat const &other)
{
    if (this != &other)
    {
        Animal::operator=(other);
    }
    return *this;
}
Cat::~Cat()
{

    std::cout << "Cat destroyed" << std::endl;
}
void Cat::makeSound() const { std::cout << "Meow!" << std::endl; }
