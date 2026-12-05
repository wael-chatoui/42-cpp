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
        bool operator>(Fixed const &other) const;
        bool operator<(Fixed const &other) const;
        bool operator>=(Fixed const &other) const;
        bool operator<=(Fixed const &other) const;
        bool operator==(Fixed const &other) const;
        bool operator!=(Fixed const &other) const;
        Fixed operator+(Fixed const &other) const;
        Fixed operator-(Fixed const &other) const;
        Fixed operator*(Fixed const &other) const;
        Fixed operator/(Fixed const &other) const;
        Fixed &operator++(void);
        Fixed operator++(int);
        Fixed &operator--(void);
        Fixed operator--(int);
        static Fixed &min(Fixed &a, Fixed &b);
        static Fixed const &min(Fixed const &a, Fixed const &b);
        static Fixed &max(Fixed &a, Fixed &b);
        static Fixed const &max(Fixed const &a, Fixed const &b);
};

std::ostream &operator<<(std::ostream &stream, Fixed const &value);

#endif
