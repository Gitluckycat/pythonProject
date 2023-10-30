import pandas as pd

label = ['好瓜', '坏瓜', '好瓜', '坏瓜', '好瓜']
label_name = []
s = set(label)
for i in s:
    label_name.append(i)

a = pd.value_counts(label)

print(a)
print(a[label_name[0]])