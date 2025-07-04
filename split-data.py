import os
from dataset import split_dataset

root_dir = r"C:\Users\lenovo\Desktop\人脸识别项目\CroppedYale"
train_dir = r"C:\Users\lenovo\Desktop\人脸识别项目\训练集"
test_dir = r"C:\Users\lenovo\Desktop\人脸识别项目\测试集"

if not os.path.exists(train_dir) or not os.path.exists(test_dir):
    print("数据集划分中...")
    split_dataset(root_dir, train_dir, test_dir)
    print("数据集划分完成！")
else:
    print("训练集和测试集已经存在，跳过数据集划分。")
