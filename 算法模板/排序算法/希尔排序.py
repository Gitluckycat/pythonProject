def shell_sort(a):
    """
    希尔排序，属于插入排序类，不稳定排序，通过利用增量实现跳跃式的移动，从而提高效率
    :param a:
    :return:
    """
    l = len(a)
    while True:
        l = l // 3 +1 # 增量
        for i in range(l, len(a)):
            if a[i] < a[i - l]:
                t = a[i]
                j = i - l
                while j >= 0 and t < a[j]:
                    a[j + l] = a[j]
                    j -= l

                a[j + l] = t

        if l <= 1:
            break

    return a
