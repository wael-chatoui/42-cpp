#include "Fixed.hpp"
#include <cassert>
#include <iostream>

static void testOperators(void)
{
    Fixed a(2);
    Fixed b(3);
    Fixed const c(2);
    Fixed const d(3);

    assert(a < b && b > a && a <= c && a >= c);
    assert(a == c && a != b);
    assert(!(a > b) && !(b < a) && !(b <= a) && !(a >= b));
    assert(!(a == b) && !(a != c));
    assert(a + b == Fixed(5));
    assert(a - b == Fixed(-1));
    assert(a * b == Fixed(6));
    assert(b / a == Fixed(1.5f));
    assert(&Fixed::min(a, b) == &a);
    assert(&Fixed::max(a, b) == &b);
    assert(&Fixed::min(c, d) == &c);
    assert(&Fixed::max(c, d) == &d);
    assert(a-- == Fixed(2));
    assert(a.getRawBits() == 511);
    assert(&--a == &a && a.getRawBits() == 510);
}

int main(void)
{
    Fixed a;
    Fixed const b(Fixed(5.05f) * Fixed(2));

    std::cout << a << std::endl;
    std::cout << ++a << std::endl;
    std::cout << a << std::endl;
    std::cout << a++ << std::endl;
    std::cout << a << std::endl;
    std::cout << b << std::endl;
    std::cout << Fixed::max(a, b) << std::endl;
    testOperators();
    return 0;
}
