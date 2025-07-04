import sys
import os
import cv2
import torch
import numpy as np
import pyautogui
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QFileDialog, QVBoxLayout, QWidget, QComboBox, QHBoxLayout, QGroupBox
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap, QFont
from HandTrackingModle import handDetector
from torchvision import models, transforms
import torch.nn as nn
import time
from LiteHRnet import LiteHRNet
from hand_identify import process_image_2

class GestureRecognitionApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("智能手势识别系统 v1.0")
        self.setGeometry(100, 100, 1200, 800)
        self.label_video = QLabel(self)
        self.label_video.setFixedSize(640, 480)
        self.label_video.setStyleSheet("border: 2px solid black; background-color: rgba(255, 255, 255, 0.5);")
        self.label_video.setAlignment(Qt.AlignCenter)
        self.label_result = QLabel("检测到的手势：", self)
        self.label_result.setAlignment(Qt.AlignCenter)
        self.label_result.setStyleSheet("font-size: 24px; color: green; background-color: rgba(255, 255, 255, 0.5);")
        self.label_result.setFont(QFont("Arial", 16))
        self.button_select_image = QPushButton("选择图片文件", self)
        self.button_start_camera = QPushButton("实时摄像未开启", self)
        self.button_control_mouse = QPushButton("启动手势控制鼠标", self)
        self.button_output_keypoints = QPushButton("输出手势关键点", self)
        self.button_exit = QPushButton("退出", self)
        self.model_selector = QComboBox(self)
        self.model_selector.addItem("自定义HRNet + ResNet变体")
        self.model_selector.addItem("MobileNetV2 + RandomForest")
        self.model_selector.addItem("其他模型2")
        main_layout = QVBoxLayout()
        model_box = QGroupBox("选择模型")
        model_layout = QVBoxLayout()
        model_layout.addWidget(self.model_selector)
        model_box.setLayout(model_layout)
        model_box.setStyleSheet("background-color: rgba(255, 255, 255, 0.7);")
        main_layout.addWidget(model_box)
        video_box = QGroupBox("手势识别")
        video_layout = QVBoxLayout()
        video_layout.addWidget(self.label_video)
        video_layout.addWidget(self.label_result)
        video_box.setLayout(video_layout)
        video_box.setStyleSheet("background-color: rgba(255, 255, 255, 0.7);")
        main_layout.addWidget(video_box)
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.button_select_image)
        button_layout.addWidget(self.button_start_camera)
        button_layout.addWidget(self.button_control_mouse)
        button_layout.addWidget(self.button_output_keypoints)
        button_layout.addWidget(self.button_exit)
        main_layout.addLayout(button_layout)
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
        self.button_select_image.clicked.connect(self.select_image)
        self.button_start_camera.clicked.connect(self.start_camera)
        self.button_control_mouse.clicked.connect(self.control_mouse)
        self.button_output_keypoints.clicked.connect(self.output_keypoints)
        self.button_exit.clicked.connect(self.close)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.cap = None
        self.detector = handDetector(maxHands=1)
        self.mouse_control_active = False
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.litehrnet_model = LiteHRNet(in_channels=3, num_keypoints=21).to(self.device)
        checkpoint = torch.load('litehrnet_best_model (1).pth')
        self.litehrnet_model.load_state_dict(checkpoint['model_state_dict'])
        self.litehrnet_model.eval()
        self.resnet_model = models.resnet50(pretrained=True).to(self.device)
        self.resnet_model.eval()
        num_features = self.resnet_model.fc.in_features
        self.resnet_model.fc = nn.Linear(num_features, 4).to(self.device)
        self.transform = transforms.Compose([
            transforms.ToPILImage(),
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        self.current_keypoints = None
        self.plocX, self.plocY = 0, 0
        self.smoothening = 7
        self.wCam, self.hCam = 640, 480
        self.frameR = 100
        pyautogui.FAILSAFE = False

    def select_image(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "选择图像文件", "", "Images (*.png *.jpg *.jpeg)", options=options)
        if file_name:
            try:
                self.process_image(file_name)
            except Exception as e:
                print(f"图像处理出错: {e}")
                self.label_result.setText("图像处理失败，请重试。")

    def control_mouse(self):
        if not self.mouse_control_active:
            self.mouse_control_active = True
            self.button_control_mouse.setText("停止手势控制鼠标")
            if not self.cap:
                self.cap = cv2.VideoCapture(0)
                self.cap.set(3, self.wCam)
                self.cap.set(4, self.hCam)
                self.timer.start(20)
        else:
            self.mouse_control_active = False
            self.button_control_mouse.setText("启动手势控制鼠标")
            self.stop_camera()

    def start_camera(self):
        if not self.cap:
            self.cap = cv2.VideoCapture(0)
            self.cap.set(3, self.wCam)
            self.cap.set(4, self.hCam)
            self.timer.start(20)
            self.button_start_camera.setText("实时摄像已开启")
        else:
            self.stop_camera()

    def stop_camera(self):
        self.timer.stop()
        if self.cap:
            self.cap.release()
            self.cap = None
        self.label_video.clear()
        self.button_start_camera.setText("实时摄像未开启")

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return
        if self.mouse_control_active:
            img = self.detector.findHands(frame)
            lmList, _ = self.detector.findPosition(img)
            if len(lmList) != 0:
                x1, y1 = lmList[8][1:]
                x2, y2 = lmList[12][1:]
                fingers = self.detector.fingersUp()
                cv2.rectangle(img, (self.frameR, self.frameR), (self.wCam - self.frameR, self.hCam - self.frameR), (255, 0, 255), 2)
                if fingers[1] == 1 and fingers[2] == 0:
                    x3 = np.interp(x1, (self.frameR, self.wCam - self.frameR), (0, pyautogui.size().width))
                    y3 = np.interp(y1, (self.frameR, self.hCam - self.frameR), (0, pyautogui.size().height))
                    clocX = self.plocX + (x3 - self.plocX) / self.smoothening
                    clocY = self.plocY + (y3 - self.plocY) / self.smoothening
                    pyautogui.moveTo(clocX, clocY)
                    cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
                    self.plocX, self.plocY = clocX, clocY
                if fingers[1] == 1 and fingers[2] == 1:
                    length, img, lineInfo = self.detector.findDistance(8, 12, img)
                    if length < 40:
                        cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)
                        pyautogui.click()
            imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            image = QImage(imgRGB.data, imgRGB.shape[1], imgRGB.shape[0], QImage.Format_RGB888)
            self.label_video.setPixmap(QPixmap.fromImage(image))
        else:
            self.detect_and_display(frame)

    def process_image(self, file_path):
        image = cv2.imread(file_path)
        if image is None:
            self.label_result.setText("无法加载图像文件，请检查路径。")
            print(f"无法加载图像文件: {file_path}")
            return
        processed_img, detected_gestures = process_image_2(image)
        self.label_result.setText(f"检测到的手势: {detected_gestures}")
        rgb_frame = cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB)
        image = QImage(rgb_frame.data, rgb_frame.shape[1], rgb_frame.shape[0], QImage.Format_RGB888)
        self.label_video.setPixmap(QPixmap.fromImage(image))

    def output_keypoints(self):
        if self.current_keypoints is not None:
            print("当前手势关键点：")
            print(self.current_keypoints)
        else:
            print("没有检测到手势关键点。")

    def detect_and_display(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resized_frame = cv2.resize(rgb_frame, (224, 224))
        input_tensor = torch.tensor(resized_frame.transpose(2, 0, 1), dtype=torch.float32).unsqueeze(0).to(self.device) / 255.0
        with torch.no_grad():
            keypoints_heatmap = self.litehrnet_model(input_tensor)
            B, K, H, W = keypoints_heatmap.size()
            keypoints_flat = keypoints_heatmap.view(B, K, -1)
            keypoints_indices = torch.argmax(keypoints_flat, dim=2)
            x_coords = keypoints_indices % W
            y_coords = keypoints_indices // W
            keypoints_coords = torch.stack((x_coords, y_coords), dim=2).view(B, -1)
            self.current_keypoints = keypoints_coords.cpu().numpy()
            keypoints_tensor = keypoints_coords.float().to(self.device)
            resnet_input = keypoints_tensor.view(B, 21, 2).permute(0, 2, 1).contiguous()
            resnet_input = resnet_input.view(B, -1)
            outputs = self.resnet_model(resnet_input)
            _, predicted = torch.max(outputs, 1)
            gesture_class = predicted.item()
        gesture_dict = {0: "鼠标拖拽", 1: "移动", 2: "右键点击", 3: "左键点击"}
        gesture_name = gesture_dict.get(gesture_class, "未知手势")
        self.label_result.setText(f"检测到的手势: {gesture_name}")
        image = QImage(rgb_frame.data, rgb_frame.shape[1], rgb_frame.shape[0], QImage.Format_RGB888)
        self.label_video.setPixmap(QPixmap.fromImage(image))

    def closeEvent(self, event):
        self.stop_camera()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GestureRecognitionApp()
    window.show()
    sys.exit(app.exec_())
