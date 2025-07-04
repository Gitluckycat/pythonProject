import torch
import torch.optim as optim
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import transforms
from dataset import YALEDataset
from model import Facenet
from loss import CenterLossNet
from evaluate import evaluate_model
import time
import copy
import matplotlib.pyplot as plt
from torch.cuda.amp import autocast, GradScaler

transform = transforms.Compose([
    transforms.RandomRotation(30),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
    transforms.Resize((160, 160)),
    transforms.ToTensor(),
    transforms.Normalize([0.5] * 3, [0.5] * 3)
])

train_dir = r"C:\Users\32998\Desktop\人脸识别数据\训练集"
test_dir = r"C:\Users\32998\Desktop\人脸识别数据\测试集"

train_dataset = YALEDataset(train_dir, transform=transform)
test_dataset = YALEDataset(test_dir, transform=transform)

num_classes = train_dataset.num_classes
class_names = list(train_dataset.class_to_idx.keys())

train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=16, shuffle=False)

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

model = Facenet(backbone="mobilenet", num_classes=num_classes, mode="train").to(device)
assert hasattr(model, 'classifier') and model.classifier.out_features == num_classes, "模型输出层维度不匹配！"

optimizer = optim.Adam(model.parameters(), lr=1e-4, weight_decay=1e-5)
center_loss_fn = CenterLossNet(cls_num=num_classes, feature_dim=128).to(device)
ce_loss_fn = nn.CrossEntropyLoss()

scaler = GradScaler()

def train_model(model, ce_loss_fn, center_loss_fn, optimizer, num_epochs=10, alpha=0.8):
    best_model_wts = copy.deepcopy(model.state_dict())
    best_acc = 0.0
    train_losses = []
    val_losses = []
    train_accuracies = []
    val_accuracies = []
    rank1_list = []
    rank5_list = []

    for epoch in range(num_epochs):
        print(f"Epoch {epoch + 1}/{num_epochs}")
        print('-' * 10)

        model.train()
        running_loss = 0.0
        running_corrects = 0

        for inputs, labels in train_loader:
            inputs, labels = inputs.to(device), labels.to(device)

            optimizer.zero_grad()

            with autocast():
                embeddings, logits = model(inputs)

                ce_loss = ce_loss_fn(logits, labels)
                center_loss = center_loss_fn(embeddings, labels)

                loss = alpha * ce_loss + (1 - alpha) * center_loss

            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()

            running_loss += loss.item() * inputs.size(0)
            _, preds = torch.max(logits, 1)
            running_corrects += torch.sum(preds == labels.data)

        epoch_loss = running_loss / len(train_loader.dataset)
        epoch_acc = running_corrects.double() / len(train_loader.dataset)

        print(f'Training Loss: {epoch_loss:.4f} Acc: {epoch_acc:.4f}')

        train_losses.append(epoch_loss)
        train_accuracies.append(epoch_acc.item())

        model.eval()
        val_loss = 0.0
        val_corrects = 0
        with torch.no_grad():
            for inputs, labels in test_loader:
                inputs, labels = inputs.to(device), labels.to(device)
                embeddings, logits = model(inputs)
                ce_loss = ce_loss_fn(logits, labels)
                center_loss = center_loss_fn(embeddings, labels)
                loss = alpha * ce_loss + (1 - alpha) * center_loss
                val_loss += loss.item() * inputs.size(0)
                _, preds = torch.max(logits, 1)
                val_corrects += torch.sum(preds == labels.data)

        val_loss /= len(test_loader.dataset)
        val_acc = val_corrects.double() / len(test_loader.dataset)

        val_losses.append(val_loss)
        val_accuracies.append(val_acc.item())

        print(f"Validation Loss: {val_loss:.4f} Acc: {val_acc:.4f}")
        print()

        accuracy, precision, recall, f1, auc, rank1, rank5 = evaluate_model(
            model, test_loader, device, class_names=class_names
        )
        rank1_list.append(rank1)
        rank5_list.append(rank5)

        if val_acc > best_acc:
            best_acc = val_acc
            best_model_wts = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_model_wts)
    print("训练完成，开始评估模型...")

    accuracy, precision, recall, f1, auc, rank1, rank5 = evaluate_model(
        model, test_loader, device, class_names=class_names
    )
    print(f"验证准确率: {accuracy:.4f}, Rank-1: {rank1:.4f}, Rank-5: {rank5:.4f}")
    print(f"精确率: {precision:.4f}, 召回率: {recall:.4f}, F1值: {f1:.4f}, AUC: {auc:.4f}")

    return model, train_losses, val_losses, train_accuracies, val_accuracies, rank1_list, rank5_list

if __name__ == '__main__':
    best_model, train_losses, val_losses, train_accuracies, val_accuracies, rank1_list, rank5_list = train_model(
        model, ce_loss_fn, center_loss_fn, optimizer, num_epochs=50
    )

    plt.figure(figsize=(10, 6))
    plt.plot(range(1, 51), train_losses, label='Train Loss')
    plt.plot(range(1, 51), val_losses, label='Validation Loss')
    plt.title('Loss Curve for Dual-Loss FaceNet')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)
    plt.show()

    plt.figure(figsize=(10, 6))
    plt.plot(range(1, 51), train_accuracies, label='Train Accuracy')
    plt.plot(range(1, 51), val_accuracies, label='Validation Accuracy')
    plt.title('Accuracy Curve for Dual-Loss FaceNet')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.grid(True)
    plt.show()

    plt.figure(figsize=(10, 6))
    plt.plot(range(1, 51), rank1_list, label='Rank-1')
    plt.plot(range(1, 51), rank5_list, label='Rank-5')
    plt.title('Rank-1 and Rank-5 Curve for Dual-Loss FaceNet')
    plt.xlabel('Epochs')
    plt.ylabel('Rank')
    plt.legend()
    plt.grid(True)
    plt.show()
