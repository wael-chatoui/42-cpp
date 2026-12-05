#include "MateriaSource.hpp"
#include "AMateria.hpp"

MateriaSource::MateriaSource()
{ for (int i = 0; i < 4; ++i) _templates[i] = 0; }
MateriaSource::MateriaSource(MateriaSource const &other)
{
    for (int i = 0; i < 4; ++i) _templates[i] = 0;
    copyTemplates(other);
}
void MateriaSource::clear()
{
    for (int i = 0; i < 4; ++i)
    {
        delete _templates[i];
        _templates[i] = 0;
    }
}
void MateriaSource::copyTemplates(MateriaSource const &other)
{
    try
    {
        for (int i = 0; i < 4; ++i)
            if (other._templates[i]) _templates[i] = other._templates[i]->clone();
    }
    catch (...) { clear(); throw; }
}
MateriaSource &MateriaSource::operator=(MateriaSource const &other)
{
    if (this != &other) { clear(); copyTemplates(other); }
    return *this;
}
MateriaSource::~MateriaSource() { clear(); }
void MateriaSource::learnMateria(AMateria *m)
{
    if (!m) return;
    try
    {
        for (int i = 0; i < 4; ++i)
            if (!_templates[i]) { _templates[i] = m->clone(); break; }
    }
    catch (...) { delete m; throw; }
    delete m;
}
AMateria *MateriaSource::createMateria(std::string const &type)
{
    for (int i = 0; i < 4; ++i)
        if (_templates[i] && _templates[i]->getType() == type)
            return _templates[i]->clone();
    return 0;
}
