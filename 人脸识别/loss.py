import torch
import torch.nn as nn
import torch.nn.functional as F

class CenterLossNet(nn.Module):
    def __init__(self, cls_num=38, feature_dim=128, weight=1.0):
        super(CenterLossNet, self).__init__()
        self.centers = nn.Parameter(torch.randn(cls_num, feature_dim))
        self.weight = weight

    def forward(self, features, labels, reduction='mean'):
        _features = F.normalize(features, p=2, dim=1)
        centers_batch = self.centers.index_select(dim=0, index=labels.long())
        squared_diff = torch.pow(_features - centers_batch, 2)

        if reduction == 'sum':
            loss = torch.sum(squared_diff) / 2
        elif reduction == 'mean':
            loss = torch.sum(squared_diff) / 2 / features.size(0)
        else:
            raise ValueError(f"{reduction} is not a valid value for reduction")

        return self.weight * loss
