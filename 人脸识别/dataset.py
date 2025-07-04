import os
import random
import shutil

def split_dataset(root_dir, train_dir, test_dir, test_ratio=0.2):
    os.makedirs(train_dir, exist_ok=True)
    os.makedirs(test_dir, exist_ok=True)

    for label_folder in os.listdir(root_dir):
        label_folder_path = os.path.join(root_dir, label_folder)

        if os.path.isdir(label_folder_path):
            all_images = [os.path.join(label_folder_path, img) for img in os.listdir(label_folder_path) if
                          img.lower().endswith('.pgm')]

            if not all_images:
                print(f"警告：类别 {label_folder} 下没有图像文件，跳过该类别。")
                continue

            test_count = int(len(all_images) * test_ratio)
            test_images = random.sample(all_images, test_count)
            train_images = list(set(all_images) - set(test_images))

            train_label_folder = os.path.join(train_dir, label_folder)
            test_label_folder = os.path.join(test_dir, label_folder)
            os.makedirs(train_label_folder, exist_ok=True)
            os.makedirs(test_label_folder, exist_ok=True)

            for image in train_images:
                shutil.copy(image, train_label_folder)
            for image in test_images:
                shutil.copy(image, test_label_folder)

            print(f"类别 {label_folder}：训练集包含 {len(train_images)} 张图像，测试集包含 {len(test_images)} 张图像。")

    print("数据集划分完成！")


import os
from torch.utils.data import Dataset
from PIL import Image


class YALEDataset(Dataset):
    def __init__(self, root_dir, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.image_paths = []
        self.labels = []
        self.class_to_idx = {cls: idx for idx, cls in enumerate(sorted(os.listdir(root_dir)))}

        for label in os.listdir(root_dir):
            label_path = os.path.join(root_dir, label)
            if os.path.isdir(label_path):
                for img_name in os.listdir(label_path):
                    img_path = os.path.join(label_path, img_name)
                    if img_path.lower().endswith('.pgm'):
                        self.image_paths.append(img_path)
                        self.labels.append(self.class_to_idx[label])

        self.num_classes = len(self.class_to_idx)
        print(f"数据集加载完成：共 {self.num_classes} 个类别，样本总数为 {len(self.image_paths)}")

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img = Image.open(self.image_paths[idx]).convert('RGB')
        label = self.labels[idx]
        if self.transform:
            img = self.transform(img)
        return img, label
