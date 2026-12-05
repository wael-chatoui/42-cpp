#ifndef ANIMAL_HPP
#define ANIMAL_HPP

#include <string>

class Animal
{
protected:
    std::string type;
public:
    Animal();
    Animal(Animal const &other);
    Animal &operator=(Animal const &other);
    virtual ~Animal();
    std::string const &getType() const;
    virtual void makeSound() const = 0;
};

#endif
