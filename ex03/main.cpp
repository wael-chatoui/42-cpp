#include "Point.hpp"
#include <cassert>
#include <iostream>

int main(void)
{
    Point const a(0, 0);
    Point const b(4, 0);
    Point const c(0, 4);

    assert(bsp(a, b, c, Point(1, 1)));
    assert(bsp(c, b, a, Point(1, 1)));
    assert(!bsp(a, b, c, Point(3, 3)));
    assert(!bsp(a, b, c, a));
    assert(!bsp(a, b, c, Point(2, 0)));
    assert(!bsp(a, b, c, Point(0, 2)));
    assert(!bsp(a, b, c, Point(2, 2)));
    assert(!bsp(a, a, c, Point(1, 1)));
    assert(!bsp(a, Point(2, 2), Point(4, 4), Point(1, 1)));
    std::cout << "BSP tests passed" << std::endl;
    return 0;
}
