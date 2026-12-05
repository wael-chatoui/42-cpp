#include "Point.hpp"

static long double side(Point const &a, Point const &b, Point const &point)
{
    // Promote before subtraction and multiplication to avoid signed int overflow.
    long double ax = a.getX().getRawBits();
    long double ay = a.getY().getRawBits();
    long double bx = b.getX().getRawBits();
    long double by = b.getY().getRawBits();
    long double px = point.getX().getRawBits();
    long double py = point.getY().getRawBits();

    return (bx - ax) * (py - ay) - (by - ay) * (px - ax);
}

bool bsp(Point const a, Point const b, Point const c, Point const point)
{
    long double ab = side(a, b, point);
    long double bc = side(b, c, point);
    long double ca = side(c, a, point);

    return (ab > 0 && bc > 0 && ca > 0)
        || (ab < 0 && bc < 0 && ca < 0);
}
