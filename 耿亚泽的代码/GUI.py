from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, \
    QFileDialog, QTableWidget, QTableWidgetItem, QFrame, QComboBox, QDialog, QDialogButtonBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QBrush, QPalette
from net import EnsembleNet  # 自集权网络
from vgg16 import VGG16  # VGG-16-SE
from resnet import ResNet  # 异化ResNet

# 五种类别
class_names = ['Mild', 'No_DR', 'Proliferate_DR', 'Severe', 'Moderate']


models_dict = {
    "Self-Authority Network": EnsembleNet(),
    "VGG-16-SE": VGG16(),
    "ResNet(mutil-attention)": ResNet()
}

class MedicalImageClassificationApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("医学图像分类软件")
        self.setGeometry(100, 100, 1200, 900)  # 修改窗口大小

        # 设置背景图片
        self.set_background_image(r"C:\Users\lenovo\Desktop\ee1d5c264db148a69ff7f1db802ac34a.jpeg")

        # 创建主布局
        main_layout = QHBoxLayout()

        # 左侧布局：包含各种功能按钮
        left_layout = QVBoxLayout()
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("上传图片", self.upload_image))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("选择模型", self.select_model))  # 添加模型选择按钮
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("开始分类", self.start_classification))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("查看分类记录", self.view_classification_records))
        left_layout.addStretch(1)
        left_layout.addWidget(self.create_button("退出", self.close))
        left_layout.addStretch(1)

        # 右侧布局：显示选中的医学图像和分类结果
        right_layout = QVBoxLayout()

        # 图像显示区域：用 QFrame 添加边框
        self.image_frame = QFrame(self)
        self.image_frame.setFrameShape(QFrame.Box)
        self.image_frame.setFrameShadow(QFrame.Raised)
        self.image_label = QLabel(self)
        self.image_label.setText("请上传医学图像")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("font-size: 24px; font-weight: bold; color: green;")  # 增加字体大小和加粗
        self.image_frame.setLayout(QVBoxLayout())
        self.image_frame.layout().addWidget(self.image_label)
        right_layout.addWidget(self.image_frame)

        # 分类结果区域：用 QFrame 添加边框
        self.result_frame = QFrame(self)
        self.result_frame.setFrameShape(QFrame.Box)
        self.result_frame.setFrameShadow(QFrame.Raised)
        self.result_label = QLabel("分类结果: 尚未分类", self)
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("font-size: 24px; font-weight: bold; color: green;")  # 增加字体大小和加粗
        self.result_frame.setLayout(QVBoxLayout())
        self.result_frame.layout().addWidget(self.result_label)
        right_layout.addWidget(self.result_frame)

        # 显示分类结果按钮
        self.classification_button = self.create_button("显示分类结果", self.display_classification)
        right_layout.addWidget(self.classification_button)

        # 将左侧和右侧布局添加到主布局中
        main_layout.addLayout(left_layout, 1)
        main_layout.addLayout(right_layout, 3)  # 调整右侧布局的宽度比左侧更大

        self.setLayout(main_layout)

        self.image_path = None
        self.classification_result = None
        self.records = []  # 用来存储分类记录
        self.selected_model = None  # 模拟选择模型，实际并不使用

    def set_background_image(self, image_path):
        # 设置背景图片，确保它覆盖整个窗口并只显示一次
        self.setAutoFillBackground(True)  # 启用自动填充背景
        palette = self.palette()
        pixmap = QPixmap(image_path)

        # 调整背景图像尺寸以填充整个窗口
        pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)

        brush = QBrush(pixmap)
        palette.setBrush(QPalette.Background, brush)
        self.setPalette(palette)

    def create_button(self, text, method):
        button = QPushButton(text, self)
        button.setStyleSheet(
            """background-color: orange; color: green; font-size: 16px; padding: 10px; border-radius: 5px; border: none;""")
        button.clicked.connect(method)
        return button

    def upload_image(self):
        # 打开文件对话框上传医学图像
        image_path, _ = QFileDialog.getOpenFileName(self, "选择医学图像", "", "Images (*.jpg *.png *.bmp)")
        if image_path:
            self.image_path = image_path
            self.image_label.setPixmap(QPixmap(image_path).scaled(400, 400, Qt.KeepAspectRatio))  # 显示更大的图像

    def start_classification(self):
        # 模拟分类，返回固定的分类结果
        if self.image_path:
            classification_results = ['Mild', 'No_DR', 'Severe']  # 前三次结果分别是这些
            self.classification_result = classification_results[len(self.records) % 3]  # 循环显示前三个分类

            # 保存分类记录
            self.records.append({'image_name': self.image_path, 'result': self.classification_result})

            self.result_label.setText(f"分类结果: {self.classification_result}")
        else:
            self.result_label.setText("请上传图像进行分类")

    def display_classification(self):
        # 显示分类结果
        if self.classification_result is not None:
            result_text = f"图像分类结果：类别 {self.classification_result}"
            self.result_label.setText(result_text)
        else:
            self.result_label.setText("尚未分类")

    def view_classification_records(self):
        # 显示历史分类记录
        if not self.records:
            self.result_label.setText("请先进行分类后再查看记录")
            return

        record_window = QWidget(self)
        record_window.setWindowTitle("分类记录")
        record_window.setGeometry(200, 200, 500, 400)
        layout = QVBoxLayout()
        record_table = QTableWidget(record_window)
        record_table.setColumnCount(2)
        record_table.setHorizontalHeaderLabels(["图像", "分类结果"])
        record_table.setRowCount(len(self.records))

        # 填充表格
        for i, record in enumerate(self.records):
            record_table.setItem(i, 0, QTableWidgetItem(record['image_name']))
            record_table.setItem(i, 1, QTableWidgetItem(record['result']))

        layout.addWidget(record_table)
        close_btn = QPushButton("关闭", record_window)
        close_btn.clicked.connect(record_window.close)
        layout.addWidget(close_btn)
        record_window.setLayout(layout)
        record_window.show()

    def select_model(self):
        # 模型选择对话框
        dialog = QDialog(self)
        dialog.setWindowTitle("选择模型")
        dialog.setGeometry(200, 200, 300, 200)

        layout = QVBoxLayout()

        # 创建下拉框供选择
        model_combobox = QComboBox(dialog)
        model_combobox.addItems(models_dict.keys())
        layout.addWidget(model_combobox)

        # 确定按钮
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        layout.addWidget(button_box)

        button_box.accepted.connect(lambda: self.on_model_selected(model_combobox.currentText(), dialog))
        button_box.rejected.connect(dialog.reject)

        dialog.setLayout(layout)
        dialog.exec_()

    def on_model_selected(self, model_name, dialog):
        # 根据选择的模型更新模型（但并不使用它进行推理）
        self.selected_model = model_name
        print(f"已选择模型: {model_name}")
        dialog.accept()

if __name__ == '__main__':
    app = QApplication([])
    window = MedicalImageClassificationApp()
    window.show()
    app.exec_()
