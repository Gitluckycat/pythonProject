import json
from pathlib import Path

data_root = Path("C:/Users/32998/Desktop/FreiHAND")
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

image_id_to_info_test = {image["id"]: image for image in test_data["images"]}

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

print("Test set COCO annotations have been saved to", output_file_test)
