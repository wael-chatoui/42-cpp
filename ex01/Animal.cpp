#include "Animal.hpp"
#include <iostream>

Animal::Animal() : type("Animal") { std::cout << "Animal constructed" << std::endl; }
Animal::Animal(Animal const &other) : type(other.type) { std::cout << "Animal copied" << std::endl; }
Animal &Animal::operator=(Animal const &other)
{
    if (this != &other) type = other.type;
    return *this;
}
Animal::~Animal() { std::cout << "Animal destroyed" << std::endl; }
std::string const &Animal::getType() const { return type; }
void Animal::makeSound() const { std::cout << "Animal sound" << std::endl; }
