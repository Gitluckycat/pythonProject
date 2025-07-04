import os
import shutil
from sklearn.model_selection import train_test_split


def split_data(source_dir, target_dir, test_size=0.2):
    """
    将数据集按照指定比例划分为训练集和测试集，并保持类别结构
    """
    categories = os.listdir(source_dir)  # 获取所有类别文件夹

    # 创建训练集和测试集的目标文件夹
    train_dir = os.path.join(target_dir, 'train')
    test_dir = os.path.join(target_dir, 'test')

    # 如果目标文件夹不存在，则创建
    if not os.path.exists(train_dir):
        os.makedirs(train_dir)
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)

    # 遍历每个类别文件夹
    for category in categories:
        category_dir = os.path.join(source_dir, category)

        if os.path.isdir(category_dir):  # 确保是文件夹
            # 获取每个类别文件夹下的所有图像文件
            images = [os.path.join(category_dir, img) for img in os.listdir(category_dir) if
                      os.path.isfile(os.path.join(category_dir, img))]

            # 使用 train_test_split 进行数据划分，保持类别平衡
            train_images, test_images = train_test_split(images, test_size=test_size, random_state=42)

            # 在训练集和测试集目录下创建类别文件夹
            category_train_dir = os.path.join(train_dir, category)
            category_test_dir = os.path.join(test_dir, category)
            if not os.path.exists(category_train_dir):
                os.makedirs(category_train_dir)
            if not os.path.exists(category_test_dir):
                os.makedirs(category_test_dir)

            # 将图像移动到训练集和测试集文件夹
            for img in train_images:
                shutil.copy(img, category_train_dir)
            for img in test_images:
                shutil.copy(img, category_test_dir)

    print(f"数据集已划分完成：训练集和测试集已生成，保存路径：{target_dir}")


# 示例使用
source_dir = r'C:\Users\lenovo\Desktop\gaussian_filtered_images'  # 输入数据集的源目录路径
target_dir = r'C:\Users\lenovo\Desktop\split_data'  # 目标目录，用于保存划分后的数据集
split_data(source_dir, target_dir, test_size=0.2)
