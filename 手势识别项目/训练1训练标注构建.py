from pathlib import Path
import json

data_root = Path("D:/datasets/FreiHAND")
annotations_dir = data_root / "annotations"
train_images_dir = data_root / "training" / "rgb"

with open(annotations_dir / "freihand_train.json", "r") as f:
    train_data = json.load(f)

coco_annotations = {
    "info": train_data["info"],
    "licenses": train_data.get("licenses", []),
    "images": [],
    "annotations": [],
    "categories": [{"id": 1, "name": "hand", "supercategory": "hand"}]
}

image_id_to_info = {image["id"]: image for image in train_data["images"]}

for image in train_data["images"]:
    image["file_name"] = str(train_images_dir / image["file_name"].split("/")[-1])
    coco_annotations["images"].append(image)

for annotation in train_data.get("annotations", []):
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
    coco_annotations["annotations"].append(annotation_info)

output_file = data_root / "freihand_coco_train.json"
with open(output_file, "w") as f:
    json.dump(coco_annotations, f, indent=4)
