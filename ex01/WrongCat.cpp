#include "WrongCat.hpp"
#include <iostream>

WrongCat::WrongCat()
{
    type = "WrongCat";
    std::cout << "WrongCat constructed" << std::endl;
}
WrongCat::WrongCat(WrongCat const &other) : WrongAnimal(other)
{ std::cout << "WrongCat copied" << std::endl; }
WrongCat &WrongCat::operator=(WrongCat const &other)
{
    if (this != &other)
    {
        WrongAnimal::operator=(other);
    }
    return *this;
}
WrongCat::~WrongCat()
{

    std::cout << "WrongCat destroyed" << std::endl;
}
void WrongCat::makeSound() const { std::cout << "Wrong meow!" << std::endl; }
