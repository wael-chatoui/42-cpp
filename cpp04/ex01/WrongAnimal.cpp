#include "WrongAnimal.hpp"
#include <iostream>

WrongAnimal::WrongAnimal() : type("WrongAnimal") { std::cout << "WrongAnimal constructed" << std::endl; }
WrongAnimal::WrongAnimal(WrongAnimal const &other) : type(other.type) { std::cout << "WrongAnimal copied" << std::endl; }
WrongAnimal &WrongAnimal::operator=(WrongAnimal const &other)
{
    if (this != &other) type = other.type;
    return *this;
}
WrongAnimal::~WrongAnimal() { std::cout << "WrongAnimal destroyed" << std::endl; }
std::string const &WrongAnimal::getType() const { return type; }
void WrongAnimal::makeSound() const { std::cout << "WrongAnimal sound" << std::endl; }
