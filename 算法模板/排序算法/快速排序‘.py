def swap(a, i, j):
    a[i], a[j] = a[j], a[i]


def partition(a, l, r):
    base = l
    index = base + 1
    i = index
    while i <= r:
        if a[i] <= a[base]:
            swap(a, i, index)
            index += 1
        i += 1

    swap(a, base, index - 1)

    return index - 1


def quickSort(a, l=0, r=len(a)):
    if l < r:
        part = partition(a, l, r)
        quickSort(a, l, part - 1)
        quickSort(a, part + 1, r)

    return a