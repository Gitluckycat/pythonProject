import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models
import torch.nn.init as init

class Facenet(nn.Module):
    def __init__(self, backbone="mobilenet", dropout_keep_prob=0.5, embedding_size=128, num_classes=38, mode="train"):
        super(Facenet, self).__init__()

        if backbone == "mobilenet":
            self.backbone = models.mobilenet_v2(pretrained=True).features
            flat_shape = 1280
        else:
            raise ValueError(f'Unsupported backbone - `{backbone}`, Use mobilenet.')

        self.global_avg_pool = nn.AdaptiveAvgPool2d(1)
        self.Dropout = nn.Dropout(1 - dropout_keep_prob)
        self.Bottleneck = nn.Linear(flat_shape, embedding_size, bias=False)
        self.last_bn = nn.BatchNorm1d(embedding_size, eps=0.001, momentum=0.1, affine=True)

        if mode == "train":
            self.classifier = nn.Linear(embedding_size, num_classes)

        self._initialize_weights()

    def forward(self, x):
        x = self.backbone(x)
        x = self.global_avg_pool(x)
        x = x.view(x.size(0), -1)
        x = self.Dropout(x)
        embeddings = self.Bottleneck(x)
        x = self.last_bn(embeddings)
        embeddings = F.normalize(x, p=2, dim=1)

        if hasattr(self, 'classifier'):
            logits = self.classifier(embeddings)
            return embeddings, logits

        return embeddings

    def forward_classifier(self, x):
        logits = self.classifier(x)
        return logits

    def _initialize_weights(self):
        init.xavier_normal_(self.Bottleneck.weight)
        if self.Bottleneck.bias is not None:
            init.zeros_(self.Bottleneck.bias)

        if hasattr(self, 'classifier'):
            init.xavier_normal_(self.classifier.weight)
            if self.classifier.bias is not None:
                init.zeros_(self.classifier.bias)

        init.ones_(self.last_bn.weight)
        init.zeros_(self.last_bn.bias)
