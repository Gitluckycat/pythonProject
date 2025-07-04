import os
import torch
import torch.optim as optim
import torch.nn as nn
import matplotlib.pyplot as plt
from net import EnsembleNet
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, cohen_kappa_score
import torch.nn.functional as F
import numpy as np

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

    return train_loader, val_loader

# 获取数据加载器
train_loader, val_loader = get_data_loaders(train_dir, val_dir, batch_size=16)

# 初始化集成网络
ensemble_net = EnsembleNet(wA=0.5, wB=0.5).to(device)  # 将网络移到GPU上

# 获取优化器
optimizer = optim.Adam(ensemble_net.parameters(), lr=5e-5, weight_decay=5e-3)  # 学习率已调小
criterion = nn.CrossEntropyLoss()  # 用于分类任务的损失函数

# 学习率调度
def lr_scheduler(epoch, optimizer):
    if epoch == 60:
        for param_group in optimizer.param_groups:
            param_group['lr'] = 5e-6
    elif epoch == 80:
        for param_group in optimizer.param_groups:
            param_group['lr'] = 5e-7
    elif epoch == 90:
        for param_group in optimizer.param_groups:
            param_group['lr'] = 5e-8

# 训练和评估函数
def train_and_evaluate(model, train_loader, val_loader, epochs=100, device='cuda'):
    train_losses = []
    val_accuracies = []

    # 检查训练集和验证集标签范围
    check_dataset_labels(train_loader)
    check_dataset_labels(val_loader)

    # 初始化混合精度Scaler
    scaler = torch.cuda.amp.GradScaler()

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        print(f"Epoch {epoch + 1}/{epochs}")
        optimizer.zero_grad()

        for i, (data, target) in enumerate(train_loader):
            data, target = data.to(device), target.to(device)

            # 检查标签范围，确保标签值在[0, num_classes-1]的范围内
            if target.min() < 0 or target.max() >= 5:  # 假设有5个类别
                print(f"Invalid target values detected: {target}")
                continue  # 跳过这个batch

            # 确保数据没有NaN或Inf
            assert not torch.isnan(data).any(), "Data contains NaN values!"
            assert not torch.isinf(data).any(), "Data contains Inf values!"
            assert not torch.isnan(target).any(), "Target contains NaN values!"
            assert not torch.isinf(target).any(), "Target contains Inf values!"

            # 前向传播并启用混合精度
            with torch.cuda.amp.autocast():
                output = model(data)  # 使用图像数据作为模型输入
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

        # 调整学习率
        lr_scheduler(epoch, optimizer)

        # 清理GPU缓存
        torch.cuda.empty_cache()

        print(f"Epoch [{epoch + 1}/{epochs}], Loss: {running_loss / len(train_loader)}")

        train_losses.append(running_loss / len(train_loader))

    # 绘制训练曲线
    plot_training_curve(train_losses)

    # 训练完成后评估模型
    evaluate(model, val_loader, device)


def check_dataset_labels(loader):
    """
    检查数据集中的标签是否在正确的范围内
    """
    for i, (data, target) in enumerate(loader):
        # 打印标签的最小值和最大值，检查是否在[0, n_classes-1]范围内
        print(f"Batch {i} - Target min: {target.min().item()}, Target max: {target.max().item()}")

        # 检查标签是否在合法范围内，假设我们有 5 个类别
        if target.min() < 0 or target.max() >= 5:  # 假设标签范围是0到4
            print(f"Invalid target values detected in batch {i}")
            # 可以选择继续处理下一个batch，或者抛出错误
            raise ValueError(f"Invalid target values detected in batch {i}. Labels must be between 0 and 4.")
        break  # 只检查第一个批次就可以，后续根据需要可以移除此行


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


def plot_training_curve(train_losses):
    plt.figure()
    plt.plot(train_losses, label="Training Loss")
    plt.title("Training Loss")
    plt.xlabel("Epochs")
    plt.ylabel("Loss")
    plt.legend()
    plt.show()


# 训练过程
train_and_evaluate(ensemble_net, train_loader, val_loader, epochs=100, device=device)
