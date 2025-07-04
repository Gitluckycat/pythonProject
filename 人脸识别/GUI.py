from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QLabel, QFileDialog, QTableWidget, QTableWidgetItem
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import cv2
import numpy as np
import torch
import torchvision
import torch.nn as nn
from torchvision import transforms
from PyQt5.QtGui import QPixmap, QImage, QPalette, QBrush
from datetime import datetime

resnet_model = torchvision.models.resnet50(pretrained=True)
modules = list(resnet_model.children())[:-1]  # 去除最后的全连接层
resnet_model = nn.Sequential(*modules)
resnet_model.eval()

class FaceRecognitionApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("人脸识别与信息管理软件")
        self.setGeometry(100, 100, 1600, 900)

        self.default_face = QPixmap(r"C:\Users\lenovo\Desktop\人脸核身.png")
        self.current_face = self.default_face
        self.set_background_image(r"C:\Users\lenovo\Desktop\0d7871bf-6f9d-4c5a-a7d5-10f9cc117ca4.webp")

        main_layout = QHBoxLayout()

        left_layout = QVBoxLayout()

        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("人脸信息录入", self.start_face_entry))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("人脸识别", self.start_camera_check_in))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("数据管理", self.start_data_management))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("识别记录", self.view_recognition_records))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("退出", self.close))
        left_layout.addStretch(1)

        middle_layout = QVBoxLayout()
        self.face_image_label = QLabel(self)
        self.face_image_label.setPixmap(self.default_face.scaled(250, 250, Qt.KeepAspectRatio))
        self.face_image_label.setStyleSheet("border: 2px solid gray;")
        middle_layout.addWidget(self.face_image_label, alignment=Qt.AlignCenter)

        method_layout = QVBoxLayout()

        camera_label = QLabel("摄像头采集录入人脸信息", self)
        camera_label.setAlignment(Qt.AlignLeft)
        camera_label.setStyleSheet("font-size: 24px; color: white; font-weight: bold;")
        camera_button = self.create_button("摄像头录入", self.start_camera_entry)
        method_layout.addWidget(camera_label)
        method_layout.addWidget(camera_button)

        image_label = QLabel("图片采集录入人脸信息", self)
        image_label.setAlignment(Qt.AlignLeft)
        image_label.setStyleSheet("font-size: 24px; color: white; font-weight: bold;")
        image_button = self.create_button("图片录入", self.add_person)
        method_layout.addWidget(image_label)
        method_layout.addWidget(image_button)

        method_layout.setSpacing(3)
        method_layout.addSpacing(50)
        middle_layout.addLayout(method_layout)

        right_layout = QVBoxLayout()
        right_layout.addStretch(1)
        self.name_input = self.create_input("姓名:")
        self.id_input = self.create_input("个人ID:")
        self.gender_input = self.create_input("性别:")
        self.age_input = self.create_input("年龄:")
        self.company_input = self.create_input("公司:")
        right_layout.addWidget(self.name_input)
        right_layout.addWidget(self.id_input)
        right_layout.addWidget(self.gender_input)
        right_layout.addWidget(self.age_input)
        right_layout.addWidget(self.company_input)

        self.save_button = self.create_button("保存", self.save_info_and_reset)
        right_layout.addWidget(self.save_button)

        self.recognition_button = self.create_button("识别", self.recognize_face)
        right_layout.addWidget(self.recognition_button)

        right_layout.addStretch(1)

        main_layout.addLayout(left_layout, 1)
        main_layout.addLayout(middle_layout, 2)
        main_layout.addLayout(right_layout, 2)

        self.setLayout(main_layout)

        self.records = []

    def set_background_image(self, image_path):
        palette = self.palette()
        pixmap = QPixmap(image_path)
        brush = QBrush(pixmap)
        palette.setBrush(QPalette.Background, brush)
        self.setPalette(palette)

    def create_button(self, text, method):
        button = QPushButton(text, self)
        button.setStyleSheet("""background-color: orange; color: white; font-size: 16px; padding: 10px; border-radius: 5px; border: none;""")
        button.clicked.connect(method)
        return button

    def create_input(self, label):
        input_field = QLineEdit(self)
        input_field.setPlaceholderText(label)
        input_field.setStyleSheet("""font-size: 16px; padding: 10px; background-color: #E0E0E0; border-radius: 5px; color: #333333;""")
        return input_field

    def start_face_entry(self):
        print("开始人脸信息录入")

    def start_camera_entry(self):
        pass

    def start_camera_check_in(self):
        print("开始人脸识别")

    def add_person(self):
        image_path, _ = QFileDialog.getOpenFileName(self, "选择图片", "", "Images (*.pgm *.png *.jpg *.bmp)")
        if image_path:
            self.current_face = QPixmap(image_path)
            self.face_image_label.setPixmap(self.current_face.scaled(250, 250, Qt.KeepAspectRatio))

    def recognize_face(self):
        name = self.name_input.text()
        personal_id = self.id_input.text()
        gender = self.gender_input.text()
        age = self.age_input.text()
        company = self.company_input.text()

        if not (name and personal_id and gender and age and company):
            return

        try:
            with open(f'{name}_info.txt', 'r', encoding='utf-8') as file:
                stored_info = file.read()
                match = True
                if f"姓名: {name}" not in stored_info:
                    match = False
                if f"个人ID: {personal_id}" not in stored_info:
                    match = False
                if f"性别: {gender}" not in stored_info:
                    match = False
                if f"年龄: {age}" not in stored_info:
                    match = False
                if f"公司: {company}" not in stored_info:
                    match = False

                if match:
                    print("图片匹配成功！")
                else:
                    print("图片不匹配")
        except FileNotFoundError:
            print(f"未找到名为 '{name}_info.txt' 的记录文件，请确认是否已保存此用户信息")

        self.face_image_label.setPixmap(self.default_face.scaled(250, 250, Qt.KeepAspectRatio))
        self.name_input.clear()
        self.id_input.clear()
        self.gender_input.clear()
        self.age_input.clear()
        self.company_input.clear()

    def save_info_and_reset(self):
        name = self.name_input.text()
        personal_id = self.id_input.text()
        gender = self.gender_input.text()
        age = self.age_input.text()
        company = self.company_input.text()

        if name:
            info = f"姓名: {name}\n个人ID: {personal_id}\n性别: {gender}\n年龄: {age}\n公司: {company}\n"
            with open(f'{name}_info.txt', 'w', encoding='utf-8') as f:
                f.write(info)
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            row = self.records.__len__()
            self.records.append({'name': name, 'time': current_time})

            self.name_input.clear()
            self.id_input.clear()
            self.gender_input.clear()
            self.age_input.clear()
            self.company_input.clear()

    def view_recognition_records(self):
        record_window = QWidget(self)
        record_window.setWindowTitle("识别记录")
        record_window.setGeometry(200, 200, 500, 400)
        layout = QVBoxLayout()
        record_table = QTableWidget(record_window)
        record_table.setColumnCount(2)
        record_table.setHorizontalHeaderLabels(["姓名", "打卡时间"])
        record_table.setRowCount(len(self.records))
        for i, record in enumerate(self.records):
            record_table.setItem(i, 0, QTableWidgetItem(record['name']))
            record_table.setItem(i, 1, QTableWidgetItem(record['time']))
        layout.addWidget(record_table)
        close_btn = QPushButton("关闭", record_window)
        close_btn.clicked.connect(record_window.close)
        layout.addWidget(close_btn)
        record_window.setLayout(layout)
        record_window.show()

    def start_data_management(self):
        print("启动数据管理功能")

if __name__ == '__main__':
    app = QApplication([])
    window = FaceRecognitionApp()
    window.show()
    app.exec_()
