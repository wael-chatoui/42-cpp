#ifndef MATERIASOURCE_HPP
#define MATERIASOURCE_HPP

#include "IMateriaSource.hpp"

class MateriaSource : public IMateriaSource
{
private:
    AMateria *_templates[4];
    void clear();
    void copyTemplates(MateriaSource const &other);
public:
    MateriaSource();
    MateriaSource(MateriaSource const &other);
    MateriaSource &operator=(MateriaSource const &other);
    virtual ~MateriaSource();
    // Consumes a heap-allocated prototype, even when full. Stores a clone.
    // The caller must not use/delete the prototype after this call.
    virtual void learnMateria(AMateria *m);
    // The caller owns the returned clone (or receives 0 for an unknown type).
    virtual AMateria *createMateria(std::string const &type);
};

#endif
