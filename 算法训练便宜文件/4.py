def Gcd(x, y):
    if x <= 0 or y <= 0:
        return 0

    if x % y == 0:

        return y

    else:
        return Gcd(y, x % y)


def sub(x, y):
    while x != y:
        if x > y:
            x -= y
        elif x < y:
            y -= x
    else:
        return y


a, b = map(int, input().split())
gcd_ab = Gcd(a, b)
sub_ab = sub(a, b)
print('更相减损法：', sub_ab)
print('辗转相除法', gcd_ab)
