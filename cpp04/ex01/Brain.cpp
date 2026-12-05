#include "Brain.hpp"
#include <iostream>
#include <stdexcept>

Brain::Brain() { std::cout << "Brain constructed" << std::endl; }
Brain::Brain(Brain const &other)
{
    *this = other;
    std::cout << "Brain copied" << std::endl;
}
Brain &Brain::operator=(Brain const &other)
{
    if (this != &other)
        for (unsigned int i = 0; i < 100; ++i) ideas[i] = other.ideas[i];
    return *this;
}
Brain::~Brain() { std::cout << "Brain destroyed" << std::endl; }
void Brain::setIdea(unsigned int index, std::string const &idea)
{
    if (index >= 100) throw std::out_of_range("Brain idea index");
    ideas[index] = idea;
}
std::string const &Brain::getIdea(unsigned int index) const
{
    if (index >= 100) throw std::out_of_range("Brain idea index");
    return ideas[index];
}
