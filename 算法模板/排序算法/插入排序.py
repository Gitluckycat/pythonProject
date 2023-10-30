def insertion_sort(a):
    for i in range(len(a)):
        cur_index = i
        while a[cur_index-1] > a[cur_index] and cur_index - 1 >= 0:
            a[cur_index], a[cur_index -1] = a[cur_index - 1], a[cur_index]
            cur_index = cur_index - 1

    return a