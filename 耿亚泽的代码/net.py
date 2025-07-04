import torch
import torch.nn as nn
import torch.nn.functional as F

# 自定义 RMS Pooling 层
class RMSPool2d(nn.Module):
    def __init__(self, kernel_size, stride, padding=0):
        super(RMSPool2d, self).__init__()
        self.kernel_size = kernel_size
        self.stride = stride
        self.padding = padding

    def forward(self, x):
        # 使用均方根池化，先平方每个元素，再计算均值和平方根
        # 计算局部区域的均值
        x_squared = x ** 2
        out = F.avg_pool2d(x_squared, self.kernel_size, stride=self.stride, padding=self.padding)
        out = torch.sqrt(out)  # 计算平方根
        return out


# 定义网络 A
class NetA(nn.Module):
    def __init__(self):
        super(NetA, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, kernel_size=5, stride=2, padding=2)
        self.conv2 = nn.Conv2d(32, 32, kernel_size=3, padding=1)
        self.pool1 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv3 = nn.Conv2d(32, 64, kernel_size=5, stride=2, padding=2)
        self.conv4 = nn.Conv2d(64, 64, kernel_size=3, padding=1)
        self.conv5 = nn.Conv2d(64, 64, kernel_size=3, padding=1)
        self.pool2 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv6 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.conv7 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.conv8 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.pool3 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv9 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.conv10 = nn.Conv2d(256, 256, kernel_size=3, padding=1)
        self.conv11 = nn.Conv2d(256, 256, kernel_size=3, padding=1)
        self.pool4 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv12 = nn.Conv2d(256, 512, kernel_size=3, padding=1)
        self.conv13 = nn.Conv2d(512, 512, kernel_size=3, padding=1)
        self.rms_pool = RMSPool2d(kernel_size=3, stride=3, padding=1)
        self.fc1 = nn.Linear(512 * 2 * 2, 1024)  # 根据特征图的大小计算
        self.dropout1 = nn.Dropout(0.5)
        self.maxout1 = nn.Linear(1024, 512)
        self.fc2 = nn.Linear(512, 1024)
        self.maxout2 = nn.Linear(1024, 512)
        self.fc3 = nn.Linear(512, 5)  # 确保输出5个类别

    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))
        x = self.pool1(x)
        x = F.relu(self.conv3(x))
        x = F.relu(self.conv4(x))
        x = F.relu(self.conv5(x))
        x = self.pool2(x)
        x = F.relu(self.conv6(x))
        x = F.relu(self.conv7(x))
        x = F.relu(self.conv8(x))
        x = self.pool3(x)
        x = F.relu(self.conv9(x))
        x = F.relu(self.conv10(x))
        x = F.relu(self.conv11(x))
        x = self.pool4(x)
        x = F.relu(self.conv12(x))
        x = F.relu(self.conv13(x))
        x = self.rms_pool(x)
        x = x.view(x.size(0), -1)  # 展平
        x = F.relu(self.fc1(x))
        x = self.dropout1(x)
        x = F.relu(self.maxout1(x))
        x = F.relu(self.fc2(x))
        x = F.relu(self.maxout2(x))
        x = self.fc3(x)  # 输出5个类别
        return x


class NetB(nn.Module):
    def __init__(self):
        super(NetB, self).__init__()
        self.conv1 = nn.Conv2d(3, 4, kernel_size=4, stride=2, padding=1)
        self.conv2 = nn.Conv2d(4, 4, kernel_size=3, padding=1)
        self.pool1 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv3 = nn.Conv2d(4, 64, kernel_size=4, stride=2, padding=1)
        self.conv4 = nn.Conv2d(64, 64, kernel_size=3, padding=1)
        self.conv5 = nn.Conv2d(64, 64, kernel_size=3, padding=1)
        self.pool2 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv6 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.conv7 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.conv8 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.pool3 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv9 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.conv10 = nn.Conv2d(256, 256, kernel_size=3, padding=1)
        self.conv11 = nn.Conv2d(256, 256, kernel_size=3, padding=1)
        self.pool4 = RMSPool2d(kernel_size=3, stride=2, padding=1)
        self.conv12 = nn.Conv2d(256, 512, kernel_size=3, padding=1)
        self.conv13 = nn.Conv2d(512, 512, kernel_size=3, padding=1)
        self.rms_pool = RMSPool2d(kernel_size=3, stride=3, padding=1)
        self.fc1 = nn.Linear(512 * 2 * 2, 1024)  # 根据特征图的大小计算
        self.dropout1 = nn.Dropout(0.5)
        self.maxout1 = nn.Linear(1024, 512)
        self.fc2 = nn.Linear(512, 1024)
        self.maxout2 = nn.Linear(1024, 512)
        self.fc3 = nn.Linear(512, 5)  # 确保输出5个类别

    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))
        x = self.pool1(x)
        x = F.relu(self.conv3(x))
        x = F.relu(self.conv4(x))
        x = F.relu(self.conv5(x))
        x = self.pool2(x)
        x = F.relu(self.conv6(x))
        x = F.relu(self.conv7(x))
        x = F.relu(self.conv8(x))
        x = self.pool3(x)
        x = F.relu(self.conv9(x))
        x = F.relu(self.conv10(x))
        x = F.relu(self.conv11(x))
        x = self.pool4(x)
        x = F.relu(self.conv12(x))
        x = F.relu(self.conv13(x))
        x = self.rms_pool(x)
        x = x.view(x.size(0), -1)  # 展平
        x = F.relu(self.fc1(x))
        x = self.dropout1(x)
        x = F.relu(self.maxout1(x))
        x = F.relu(self.fc2(x))
        x = F.relu(self.maxout2(x))
        x = self.fc3(x)  # 输出5个类别
        return x


# 定义集成网络
class EnsembleNet(nn.Module):
    def __init__(self, wA=0.5, wB=0.5):
        super(EnsembleNet, self).__init__()
        self.netA = NetA()
        self.netB = NetB()
        self.wA = wA
        self.wB = wB

    def forward(self, x):
        outputA = self.netA(x)
        outputB = self.netB(x)

        # 加权平均
        combined_output = self.wA * outputA + self.wB * outputB
        return combined_output