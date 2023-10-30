def half_insertion_sort(a):
    l = len(a)

    for i in range(1, l):
        ll = 0
        rr = i - 1
        t = a[i]
        while ll <= rr:
            mid = (ll + rr) // 2
            if a[mid] < t:
                ll = mid + 1
            else:
                rr = mid - 1
        print('每次找到的插入点:', ll)
        j = i - 1
        while j >= ll:
            a[j + 1] = a[j]
            j -= 1

        a[ll] = t
        print('每次折半插入排序后的结果：', a)
    return a


a = [1, 17, 18, 11, 5, 10, 6, 8]
print('排序好的结果：', half_insertion_sort(a))