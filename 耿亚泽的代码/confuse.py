import os
import torch
import torch.optim as optim
import torch.nn as nn
import matplotlib.pyplot as plt
from resnet import ResNet  # 引入ResNet架构
from vgg16 import VGG16  # 引入VGG-16架构
from net import EnsembleNet  # 保持EnsembleNet，假设它是一个集成网络
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, Dataset, Subset
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, cohen_kappa_score
import random

# 设置环境变量，确保只使用一个OpenMP运行时
os.environ["KMP_DUPLICATE_LIB_OK"] = "FALSE"  # 禁止重复的OpenMP运行时加载
os.environ["OMP_NUM_THREADS"] = "1"  # 限制使用一个OpenMP线程，避免多线程冲突

# 使用PyTorch限制OpenMP线程数
torch.set_num_threads(1)  # 设置PyTorch的线程数为1，防止多线程冲突
torch.set_num_interop_threads(1)  # 设置PyTorch的inter-op线程数为1，确保一致性

# 使用GPU加速
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

# 数据集路径设置
source_dir = r"C:\Users\lenovo\Desktop\gaussian_filtered_images"
target_dir = r"C:\Users\lenovo\Desktop\split_data"

# 获取数据加载器
train_dir = os.path.join(target_dir, 'train')
val_dir = os.path.join(target_dir, 'test')


def get_data_loaders(train_dir, val_dir, batch_size=16):
    # 定义数据预处理：裁剪、转换为Tensor和归一化
    transform = transforms.Compose([
        transforms.Resize((224, 224)),  # 缩放到 224x224
        transforms.ToTensor(),  # 转换为Tensor
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])  # 归一化
    ])

    # 加载训练集和验证集，假设文件夹结构为：每个子文件夹是一个类别
    train_dataset = datasets.ImageFolder(train_dir, transform=transform)
    val_dataset = datasets.ImageFolder(val_dir, transform=transform)

    # 创建数据加载器
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    return train_loader, val_loader, train_dataset


# 获取数据加载器
train_loader, val_loader, train_dataset = get_data_loaders(train_dir, val_dir, batch_size=16)


# 定义数据采样器类（有放回采样）
class BaggingSampler(Dataset):
    def __init__(self, original_dataset, num_samples=None):
        self.original_dataset = original_dataset
        self.num_samples = num_samples if num_samples else len(original_dataset)

    def __len__(self):
        return self.num_samples

    def __getitem__(self, idx):
        sampled_idx = random.randint(0, len(self.original_dataset) - 1)  # 有放回采样
        return self.original_dataset[sampled_idx]


# 初始化模型
def create_model(model_type="ensemble"):
    if model_type == "resnet":
        model = ResNet().to(device)
    elif model_type == "vgg16":
        model = VGG16().to(device)
    elif model_type == "ensemble":
        model = EnsembleNet(wA=0.5, wB=0.5).to(device)
    else:
        raise ValueError("Unknown model type")
    return model


# 获取优化器
def get_optimizer(model):
    return optim.Adam(model.parameters(), lr=5e-5, weight_decay=5e-3)


# 训练和评估函数
def train_and_evaluate(model, train_loader, val_loader, epochs=100, device='cuda'):
    train_losses = []
    val_accuracies = []

    # 初始化混合精度Scaler
    scaler = torch.cuda.amp.GradScaler()

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        print(f"Epoch {epoch + 1}/{epochs}")
        optimizer.zero_grad()

        for i, (data, target) in enumerate(train_loader):
            data, target = data.to(device), target.to(device)

            # 前向传播并启用混合精度
            with torch.cuda.amp.autocast():
                output = model(data)
                target = target.long()  # 转换为 long 类型以适应 CrossEntropyLoss
                loss = criterion(output, target)

            # 梯度反向传播
            scaler.scale(loss).backward()

            # 梯度裁剪（防止梯度爆炸）
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

            # 梯度累积，每4个小批量更新一次
            if (i + 1) % 4 == 0:  # 这里的4可以调整，根据显存大小
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()

            running_loss += loss.item()

        print(f"Epoch [{epoch + 1}/{epochs}], Loss: {running_loss / len(train_loader)}")
        train_losses.append(running_loss / len(train_loader))

    # 训练完成后评估模型
    evaluate(model, val_loader, device)


# 评估模型
def evaluate(model, val_loader, device='cuda'):
    model.eval()
    all_preds = []
    all_targets = []

    with torch.no_grad():
        for data, target in val_loader:
            data, target = data.to(device), target.to(device)
            output = model(data)

            # 不需要手动添加softmax，CrossEntropyLoss内部已经处理
            preds = output.argmax(dim=1)

            all_preds.append(preds.cpu().numpy())
            all_targets.append(target.cpu().numpy())

    all_preds = np.concatenate(all_preds)
    all_targets = np.concatenate(all_targets)

    # 计算分类评估指标
    accuracy = accuracy_score(all_targets, all_preds)
    precision = precision_score(all_targets, all_preds, average='weighted')
    recall = recall_score(all_targets, all_preds, average='weighted')
    f1 = f1_score(all_targets, all_preds, average='weighted')
    kappa = cohen_kappa_score(all_targets, all_preds)

    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(f"Precision: {precision:.2f}")
    print(f"Recall: {recall:.2f}")
    print(f"F1 Score: {f1:.2f}")
    print(f"Kappa Score: {kappa:.2f}")


# Bagging过程：数据采样，训练基分类器，模型融合
def bagging(train_dataset, val_loader, num_classifiers=3, epochs=100):
    models = []
    samplers = []

    for i in range(num_classifiers):
        # 创建不同的训练子集
        sampler = BaggingSampler(train_dataset)
        samplers.append(sampler)

        # 获取训练子集的DataLoader
        bagging_train_loader = DataLoader(sampler, batch_size=16, shuffle=True)

        # 随机选择不同的模型类型（ResNet, VGG16, EnsembleNet）
        model_type = random.choice(["resnet", "vgg16", "ensemble"])
        model = create_model(model_type)
        models.append(model)

        optimizer = get_optimizer(model)
        criterion = nn.CrossEntropyLoss()

        # 训练模型
        train_and_evaluate(model, bagging_train_loader, val_loader, epochs=epochs, device=device)

    return models


# Bagging训练与评估
models = bagging(train_dataset, val_loader, num_classifiers=3, epochs=100)


# 集成预测：基于投票机制对结果进行融合
def ensemble_predict(models, data_loader):
    all_preds = np.zeros((len(data_loader.dataset), len(models)))

    for i, model in enumerate(models):
        model.eval()
        with torch.no_grad():
            for idx, (data, _) in enumerate(data_loader):
                data = data.to(device)
                output = model(data)
                preds = output.argmax(dim=1).cpu().numpy()
                all_preds[idx * data.size(0):(idx + 1) * data.size(0), i] = preds

    final_preds = np.apply_along_axis(lambda x: np.bincount(x.astype(int)).argmax(), axis=1, arr=all_preds)
    return final_preds


# 对验证集进行集成预测
ensemble_preds = ensemble_predict(models, val_loader)

# 计算集成预测的性能
all_targets = [target for _, target in val_loader]
all_targets = np.concatenate(all_targets)

accuracy = accuracy_score(all_targets, ensemble_preds)
print(f"Ensemble Accuracy: {accuracy * 100:.2f}%")
