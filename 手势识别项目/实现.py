import torch.optim as optim
import torch.nn as nn
import torch
import matplotlib.pyplot as plt
from LiteHRnet import LiteHRNet
from processing import COCOFreiHANDDataset
from torch.utils.data import DataLoader
import os


class EarlyStopping:
    def __init__(self, patience=5, verbose=False, delta=0):
        self.patience = patience
        self.verbose = verbose
        self.delta = delta
        self.counter = 0
        self.best_loss = None
        self.early_stop = False

    def __call__(self, val_loss, model, epoch, path='checkpoint.pth'):
        if self.best_loss is None:
            self.best_loss = val_loss
            self.save_checkpoint(val_loss, model, epoch, path)
        elif val_loss > self.best_loss - self.delta:
            self.counter += 1
            if self.verbose:
                print(f"EarlyStopping counter: {self.counter} out of {self.patience}")
            if self.counter >= self.patience:
                self.early_stop = True
        else:
            self.best_loss = val_loss
            self.save_checkpoint(val_loss, model, epoch, path)
            self.counter = 0

    def save_checkpoint(self, val_loss, model, epoch, path):
        if self.verbose:
            print(f"Validation loss improved to {val_loss:.4f}. Saving model...")
        torch.save({
            'epoch': epoch + 1,
            'model_state_dict': model.state_dict(),
            'loss': val_loss,
        }, path)


def generate_heatmap(keypoints, heatmap_size, sigma=2):
    B, K, _ = keypoints.shape
    H, W = heatmap_size
    device = keypoints.device
    heatmaps = torch.zeros((B, K, H, W), device=device)

    for b in range(B):
        for k in range(K):
            x, y = keypoints[b, k]
            if x < 0 or y < 0:
                continue
            xx, yy = torch.meshgrid(torch.arange(0, W, device=device), torch.arange(0, H, device=device))
            d2 = (xx - x) ** 2 + (yy - y) ** 2
            exp = torch.exp(-d2 / (2 * sigma ** 2))
            heatmaps[b, k] = exp
    return heatmaps


if __name__ == '__main__':
    train_ann_file = r"C:\Users\32998\Desktop\FreiHAND\freihand_coco_train.json"
    train_images_dir = r"C:\Users\32998\Desktop\FreiHAND\training\rgb"
    train_dataset = COCOFreiHANDDataset(train_ann_file, train_images_dir)
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True, num_workers=0)

    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    model = LiteHRNet(in_channels=3, num_keypoints=21).to(device)

    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)

    early_stopping = EarlyStopping(patience=5, verbose=True)

    best_model_path = 'litehrnet_best_model.pth'
    best_loss = float('inf')

    start_epoch = 0
    all_batch_losses = []

    num_epochs = 50
    for epoch in range(start_epoch, num_epochs):
        model.train()
        running_loss = 0.0

        for i, (images, keypoints) in enumerate(train_loader):
            images = images.to(device)
            keypoints = keypoints.to(device)

            outputs = model(images)

            B, K, H, W = outputs.size()
            keypoints_heatmap = generate_heatmap(keypoints, heatmap_size=(H, W))

            loss = criterion(outputs, keypoints_heatmap)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            running_loss += loss.item()
            all_batch_losses.append(loss.item())

            if (i + 1) % 10 == 0:
                print(f"Epoch [{epoch+1}/{num_epochs}], Step [{i+1}/{len(train_loader)}], Loss: {loss.item():.4f}")

        avg_loss = running_loss / len(train_loader)
        print(f"Epoch [{epoch+1}/{num_epochs}], Average Loss: {avg_loss:.4f}")

        early_stopping(avg_loss, model, epoch, path=best_model_path)
        if early_stopping.early_stop:
            print("Early stopping triggered.")
            break

    print("Training complete.")

    plt.plot(all_batch_losses, label='Total Training Loss (Batch Level)')
    plt.xlabel('Batch')
    plt.ylabel('Loss')
    plt.title('Total Training Loss Curve (All Epochs and Batches)')
    plt.legend()
    plt.show()
