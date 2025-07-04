import numpy as np
import torch
import torch.nn.functional as F
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns


def rank_n_accuracy(logits, labels, n=1):
    if len(logits) == 0:
        return 0.0

    if isinstance(logits, np.ndarray):
        logits = torch.from_numpy(logits)

    probs = F.softmax(logits, dim=1).cpu().numpy()

    top_n_preds = np.argsort(-probs, axis=1)[:, :n]

    correct = sum(1 for i in range(len(labels)) if labels[i] in top_n_preds[i])

    return correct / len(labels) if len(labels) > 0 else 0.0


def plot_confusion_matrix(conf_matrix, class_names, top_n=10):
    conf_matrix = conf_matrix[:top_n, :top_n]
    class_names = class_names[:top_n] if class_names else []

    plt.figure(figsize=(10, 8))
    sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues",
                xticklabels=class_names, yticklabels=class_names)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title(f'Confusion Matrix (Top {top_n} Classes)')
    plt.show()


def evaluate_model(model, test_loader, device, class_names, class_mapping=None, top_n=10, batch_size=512):
    model.eval()
    all_labels, all_preds, all_embs, all_probs, all_logits = [], [], [], [], []

    with torch.no_grad():
        for images, labels in test_loader:
            images, labels = images.to(device), labels.to(device)
            embs, logits = model(images)
            probs = F.softmax(logits, dim=1)

            if class_mapping is not None:
                model_dim = logits.shape[1]
                valid_mapping = {k: v for k, v in class_mapping.items() if k < model_dim}
                mapped_probs = torch.zeros(images.size(0), len(valid_mapping), device=device)
                for new_idx, old_idx in valid_mapping.items():
                    mapped_probs[:, new_idx] = probs[:, old_idx]
                probs = mapped_probs
                _, preds = torch.max(probs, 1)
            else:
                _, preds = torch.max(logits, 1)

            all_labels.append(labels.cpu().numpy())
            all_preds.append(preds.cpu().numpy())
            all_embs.append(embs.cpu().numpy())
            all_probs.append(probs.cpu().numpy())
            all_logits.append(logits.cpu().numpy())

    labels = np.concatenate(all_labels)
    preds = np.concatenate(all_preds)
    embs = np.concatenate(all_embs)
    probs = np.concatenate(all_probs)
    logits = np.concatenate(all_logits)

    display_names = class_names
    if class_mapping is not None:
        valid_old_indices = list(valid_mapping.keys())
        mask = np.isin(labels, valid_old_indices)
        labels = labels[mask]
        preds = preds[mask]
        embs = embs[mask]
        probs = probs[mask]

        idx_mapping = {v: k for k, v in valid_mapping.items()}
        display_names = [class_names[idx_mapping[i]] for i in sorted(idx_mapping.keys())]

    accuracy = accuracy_score(labels, preds) if len(labels) > 0 else 0.0
    precision = precision_score(labels, preds, average='weighted', zero_division=0) if len(labels) > 0 else 0.0
    recall = recall_score(labels, preds, average='weighted', zero_division=0) if len(labels) > 0 else 0.0
    f1 = f1_score(labels, preds, average='weighted', zero_division=0) if len(labels) > 0 else 0.0

    try:
        auc = roc_auc_score(labels, probs, multi_class='ovr', average='weighted') if len(np.unique(labels)) > 1 else 0.0
    except:
        auc = 0.0

    rank_1 = rank_n_accuracy(logits, labels, 1) if len(labels) > 0 else 0.0
    rank_5 = rank_n_accuracy(logits, labels, 5) if len(labels) > 0 else 0.0

    # Calculate mAP (mean Average Precision)
    ap_list = []
    for i in range(len(class_names)):
        y_true = (labels == i).astype(int)  # True labels for class i
        ap = average_precision_score(y_true, probs[:, i])
        ap_list.append(ap)

    mean_ap = np.mean(ap_list) if len(ap_list) > 0 else 0.0

    # Calculate confusion matrix
    if len(labels) > 0:
        conf_matrix = confusion_matrix(labels, preds)
        plot_confusion_matrix(conf_matrix, display_names[:top_n], top_n)

    return accuracy, precision, recall, f1, auc, rank_1, rank_5, mean_ap
