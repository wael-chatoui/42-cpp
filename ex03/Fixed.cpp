#include "Fixed.hpp"
#include <cmath>

Fixed::Fixed(void) : _rawBits(0)
{
}

Fixed::Fixed(Fixed const &other) : _rawBits(0)
{
    *this = other;
}

Fixed &Fixed::operator=(Fixed const &other)
{
    if (this != &other)
        _rawBits = other.getRawBits();
    return *this;
}

Fixed::~Fixed(void)
{
}

int Fixed::getRawBits(void) const
{
    return _rawBits;
}

void Fixed::setRawBits(int const raw)
{
    _rawBits = raw;
}

Fixed::Fixed(int const value) : _rawBits(value * (1 << _fractionalBits))
{
}

Fixed::Fixed(float const value)
    : _rawBits(static_cast<int>(roundf(value * (1 << _fractionalBits))))
{
}

float Fixed::toFloat(void) const
{
    return static_cast<float>(_rawBits) / (1 << _fractionalBits);
}

int Fixed::toInt(void) const
{
    return _rawBits / (1 << _fractionalBits);
}

std::ostream &operator<<(std::ostream &stream, Fixed const &value)
{
    stream << value.toFloat();
    return stream;
}

bool Fixed::operator>(Fixed const &other) const
{
    return _rawBits > other._rawBits;
}

bool Fixed::operator<(Fixed const &other) const
{
    return _rawBits < other._rawBits;
}

bool Fixed::operator>=(Fixed const &other) const
{
    return _rawBits >= other._rawBits;
}

bool Fixed::operator<=(Fixed const &other) const
{
    return _rawBits <= other._rawBits;
}

bool Fixed::operator==(Fixed const &other) const
{
    return _rawBits == other._rawBits;
}

bool Fixed::operator!=(Fixed const &other) const
{
    return _rawBits != other._rawBits;
}

Fixed Fixed::operator+(Fixed const &other) const
{
    Fixed result;

    result.setRawBits(_rawBits + other._rawBits);
    return result;
}

Fixed Fixed::operator-(Fixed const &other) const
{
    Fixed result;

    result.setRawBits(_rawBits - other._rawBits);
    return result;
}

Fixed Fixed::operator*(Fixed const &other) const
{
    Fixed result;
    double raw = static_cast<double>(_rawBits) * other._rawBits
        / (1 << _fractionalBits);

    result.setRawBits(static_cast<int>(raw + (raw < 0 ? -0.5 : 0.5)));
    return result;
}

Fixed Fixed::operator/(Fixed const &other) const
{
    Fixed result;
    double raw = static_cast<double>(_rawBits) * (1 << _fractionalBits)
        / other._rawBits;

    result.setRawBits(static_cast<int>(raw + (raw < 0 ? -0.5 : 0.5)));
    return result;
}

Fixed &Fixed::operator++(void)
{
    ++_rawBits;
    return *this;
}

Fixed Fixed::operator++(int)
{
    Fixed previous(*this);

    ++(*this);
    return previous;
}

Fixed &Fixed::operator--(void)
{
    --_rawBits;
    return *this;
}

Fixed Fixed::operator--(int)
{
    Fixed previous(*this);

    --(*this);
    return previous;
}

Fixed &Fixed::min(Fixed &a, Fixed &b)
{
    if (a <= b)
        return a;
    return b;
}

Fixed const &Fixed::min(Fixed const &a, Fixed const &b)
{
    if (a <= b)
        return a;
    return b;
}

Fixed &Fixed::max(Fixed &a, Fixed &b)
{
    if (a >= b)
        return a;
    return b;
}

Fixed const &Fixed::max(Fixed const &a, Fixed const &b)
{
    if (a >= b)
        return a;
    return b;
}
