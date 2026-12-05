#ifndef CAT_HPP
#define CAT_HPP

#include "Animal.hpp"
#include "Brain.hpp"

class Cat : public Animal
{
private:
    Brain *_brain;
public:
    Cat();
    Cat(Cat const &other);
    Cat &operator=(Cat const &other);
    virtual ~Cat();
    virtual void makeSound() const;
    Brain *getBrain();
    Brain const *getBrain() const;
};

#endif
