#include "Point.hpp"
#include <limits>

// The full difference of two int coordinates needs one extra signed bit;
// the product of two unsigned int magnitudes needs twice their bit width.
typedef char CoordinateArithmeticNeedsWideLong[
    (std::numeric_limits<long>::digits > std::numeric_limits<int>::digits
    && std::numeric_limits<unsigned long>::digits
        >= 2 * std::numeric_limits<unsigned int>::digits) ? 1 : -1];

static unsigned long magnitude(long value)
{
    return static_cast<unsigned long>(value < 0 ? -value : value);
}

static int side(Point const &a, Point const &b, Point const &point)
{
    long dx = static_cast<long>(b.getX().getRawBits()) - a.getX().getRawBits();
    long dy = static_cast<long>(b.getY().getRawBits()) - a.getY().getRawBits();
    long qx = static_cast<long>(point.getX().getRawBits()) - a.getX().getRawBits();
    long qy = static_cast<long>(point.getY().getRawBits()) - a.getY().getRawBits();
    unsigned long left = magnitude(dx) * magnitude(qy);
    unsigned long right = magnitude(dy) * magnitude(qx);
    bool leftNegative = left != 0 && ((dx < 0) != (qy < 0));
    bool rightNegative = right != 0 && ((dy < 0) != (qx < 0));

    // Only the sign of dx*qy - dy*qx matters. Compare magnitudes instead
    // of subtracting products, since their difference could overflow long.
    if (leftNegative != rightNegative)
        return leftNegative ? -1 : 1;
    if (left == right)
        return 0;
    return ((left > right) != leftNegative) ? 1 : -1;
}

bool bsp(Point const a, Point const b, Point const c, Point const point)
{
    int ab = side(a, b, point);
    int bc = side(b, c, point);
    int ca = side(c, a, point);

    return (ab > 0 && bc > 0 && ca > 0)
        || (ab < 0 && bc < 0 && ca < 0);
}
