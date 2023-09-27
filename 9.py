from functools import cmp_to_key
a = int(input())
b = []
for i in range(a):
    t = input().split()
    b.append(t)

print(b)


def sort_1(x, y):
    if int(x[0]) > int(y[0]):
        return -1
    elif int(x[0]) == int(y[0]):
        if int(x[1]) > int(y[1]):
            return -1
        else:
            return 1
    else:
        return -1


b.sort(key=cmp_to_key(sort_1))
m = 0
ans = 0
for i in range(a):
    if int(b[i][1]) > m:
        ans += 1
        m = int(b[i][1])

print(b)
print(ans)