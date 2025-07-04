import torch
import torch.nn as nn
import json
from pathlib import Path
from torch.utils.data import DataLoader
from LiteHRnet import LiteHRNet
from processing import COCOFreiHANDDatasetEval
import os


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


data_root = Path("D:/datasets/FreiHAND")
annotations_dir = data_root / "annotations"
test_images_dir = data_root / "training" / "rgb"

with open(annotations_dir / "freihand_test.json", "r") as f:
    test_data = json.load(f)

coco_annotations_test = {
    "info": test_data["info"],
    "licenses": test_data.get("licenses", []),
    "images": [],
    "annotations": [],
    "categories": [{"id": 1, "name": "hand", "supercategory": "hand"}]
}

for image in test_data["images"]:
    image["file_name"] = str(test_images_dir / image["file_name"].split("/")[-1])
    coco_annotations_test["images"].append(image)

for annotation in test_data.get("annotations", []):
    annotation_info = {
        "id": annotation["id"],
        "image_id": annotation["image_id"],
        "category_id": 1,
        "segmentation": annotation.get("segmentation", []),
        "area": annotation["area"],
        "bbox": annotation["bbox"],
        "iscrowd": annotation["iscrowd"],
        "keypoints": annotation.get("keypoints", []),
        "num_keypoints": len(annotation.get("keypoints", [])) // 3
    }
    coco_annotations_test["annotations"].append(annotation_info)

output_file_test = data_root / "freihand_coco_test.json"
with open(output_file_test, "w") as f:
    json.dump(coco_annotations_test, f, indent=4)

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

eval_dataset = COCOFreiHANDDatasetEval(annotations_dir / "freihand_test.json", test_images_dir)
eval_loader = DataLoader(eval_dataset, batch_size=16, shuffle=False, num_workers=0)

criterion = nn.MSELoss()
eval_loss = 0.0
with torch.no_grad():
    for i, (images, keypoints) in enumerate(eval_loader):
        images = images.to(device)
        keypoints = keypoints.to(device)
        outputs = model(images)
        B, K, H, W = outputs.size()
        keypoints_heatmap = generate_heatmap(keypoints, heatmap_size=(H, W))
        loss = criterion(outputs, keypoints_heatmap)
        eval_loss += loss.item()

avg_eval_loss = eval_loss / len(eval_loader)
print(f"Average evaluation loss on test set: {avg_eval_loss:.4f}")
