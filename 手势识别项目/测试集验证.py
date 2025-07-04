import json
import torch
import torch.nn as nn
from pathlib import Path
from torch.utils.data import DataLoader
from LiteHRnet import LiteHRNet
from processing import COCOFreiHANDDatasetEval
import os
import numpy as np
from sklearn.metrics import average_precision_score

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

def extract_keypoints_from_heatmap(heatmaps):
    B, K, H, W = heatmaps.size()
    keypoints = torch.zeros(B, K, 2, device=heatmaps.device)
    for b in range(B):
        for k in range(K):
            heatmap = heatmaps[b, k]
            _, idx = torch.max(heatmap.view(-1), 0)
            y, x = divmod(idx.item(), W)
            keypoints[b, k] = torch.tensor([x, y], dtype=torch.float32, device=heatmaps.device)
    return keypoints

def calculate_pck(pred_keypoints, true_keypoints, threshold=0.05):
    pred_keypoints = pred_keypoints.to(true_keypoints.device)
    correct_keypoints = (torch.norm(pred_keypoints - true_keypoints, dim=-1) < threshold).sum().item()
    total_keypoints = true_keypoints.shape[0] * true_keypoints.shape[1]
    return correct_keypoints / total_keypoints

def calculate_oks(pred_keypoints, true_keypoints, areas, sigma=0.1):
    oks = 0
    for i in range(len(pred_keypoints)):
        dist = torch.norm(pred_keypoints[i] - true_keypoints[i], dim=-1)
        exp_term = torch.exp(-dist**2 / (2 * sigma**2))
        oks += (exp_term * areas[i]).sum().item()
    return oks / len(pred_keypoints)

def calculate_ap(pred_keypoints, true_keypoints, threshold=0.05):
    correct_keypoints = torch.norm(pred_keypoints - true_keypoints, dim=-1) < threshold
    pred_flat = correct_keypoints.view(-1).cpu()
    true_flat = torch.ones_like(pred_flat)
    return average_precision_score(true_flat.numpy(), pred_flat.numpy())

data_root = Path("C:/Users/32998/Desktop/FreiHAND")
annotations_dir = data_root / "annotations"
test_images_dir = data_root / "training" / "rgb"

with open(data_root / "freihand_coco_test.json", "r") as f:
    coco_test_data = json.load(f)

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
model = LiteHRNet(in_channels=3, num_keypoints=21).to(device)

best_model_path = 'litehrnet_best_model.pth'
if os.path.exists(best_model_path):
    checkpoint = torch.load(best_model_path)
    model.load_state_dict(checkpoint['model_state_dict'])
    print(f"Model loaded from {best_model_path}")
else:
    print("No saved model found.")
    exit()

model.eval()

eval_dataset = COCOFreiHANDDatasetEval(data_root / "freihand_coco_test.json", test_images_dir)
eval_loader = DataLoader(eval_dataset, batch_size=16, shuffle=False, num_workers=0)

criterion = nn.MSELoss()
eval_loss = 0.0
pck_all = []
oks_all = []
aps_all = []

with torch.no_grad():
    for i, (images, keypoints) in enumerate(eval_loader):
        images = images.to(device)
        keypoints = keypoints.to(device)

        outputs = model(images)

        B, K, H, W = outputs.size()
        keypoints_heatmap = generate_heatmap(keypoints, heatmap_size=(H, W))

        predicted_keypoints = extract_keypoints_from_heatmap(outputs)

        loss = criterion(outputs, keypoints_heatmap)
        eval_loss += loss.item()

        pck = calculate_pck(predicted_keypoints, keypoints)
        oks = calculate_oks(predicted_keypoints, keypoints, areas=torch.ones(B))
        ap = calculate_ap(predicted_keypoints, keypoints)

        pck_all.append(pck)
        oks_all.append(oks)
        aps_all.append(ap)

avg_eval_loss = eval_loss / len(eval_loader)
avg_pck = np.mean(pck_all)
avg_oks = np.mean(oks_all)
avg_ap = np.mean(aps_all)

print(f"Average evaluation loss on test set: {avg_eval_loss:.4f}")
print(f"Average PCK: {avg_pck:.4f}")
print(f"Average OKS: {avg_oks:.4f}")
print(f"Average AP: {avg_ap:.4f}")
