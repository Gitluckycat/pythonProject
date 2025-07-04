# dataset.py
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import datasets, transforms

def get_data_loaders(train_dir, val_dir, batch_size=32):
    """
    返回训练集和验证集的数据加载器
    """
    # 数据增强和标准化的转换（训练集使用增强，验证集只进行标准化）
    transform = transforms.Compose([
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(30),  # 随机旋转
        transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),  # 随机裁剪
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.2),  # 颜色增强
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])  # 标准化
    ])

    val_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])  # 标准化
    ])

    # 训练数据集
    train_dataset = datasets.ImageFolder(root=train_dir, transform=transform)

    # 创建训练集的数据加载器
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)

    # 验证数据集
    val_dataset = datasets.ImageFolder(root=val_dir, transform=val_transform)

    # 创建验证集的数据加载器
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    return train_loader, val_loader
