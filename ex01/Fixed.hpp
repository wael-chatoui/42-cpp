#ifndef FIXED_HPP
#define FIXED_HPP

#include <ostream>

class Fixed
{
    private:
        int _rawBits;
        static int const _fractionalBits = 8;

    public:
        Fixed(void);
        Fixed(Fixed const &other);
        Fixed &operator=(Fixed const &other);
        ~Fixed(void);
        int getRawBits(void) const;
        void setRawBits(int const raw);
        Fixed(int const value);
        Fixed(float const value);
        float toFloat(void) const;
        int toInt(void) const;
};

std::ostream &operator<<(std::ostream &stream, Fixed const &value);

#endif
