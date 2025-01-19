from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QMessageBox,
    QHBoxLayout,
    QLabel,
    QStackedWidget,
    QListWidget,
    QListWidgetItem,
    QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor
import requests
import json
import time

class APIValidator(QThread):
    """API验证线程"""
    validation_complete = pyqtSignal(bool, str)

    def __init__(self, api_key):
        super().__init__()
        self.api_key = api_key

    def run(self):
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # 发送测试请求
            response = requests.get(
                "https://api.deepseek.com/v1/models",
                headers=headers
            )
            
            if response.status_code == 200:
                self.validation_complete.emit(True, "API验证成功")
            else:
                self.validation_complete.emit(False, f"API验证失败: {response.status_code}")
                
        except Exception as e:
            self.validation_complete.emit(False, f"验证时发生错误: {str(e)}")

class ChatWorker(QThread):
    """处理API请求的工作线程"""
    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, message, api_key):
        super().__init__()
        self.message = message
        self.api_key = api_key

    def run(self):
        try:
            headers = {
                 "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "messages": [
                    {
                        "role": "user",
                        "content": self.message
                    }
                ]
            }
            
            response = requests.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers=headers,
                json=data
            )
            
            if response.status_code == 200:
                result = response.json()
                self.response_received.emit(result["choices"][0]["message"]["content"])
            else:
                self.error_occurred.emit(f"API请求失败: {response.status_code}")
                
        except Exception as e:
            self.error_occurred.emit(f"发生错误: {str(e)}")


class APIKeyWindow(QWidget):
    """API密钥验证窗口"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("API密钥验证")
        self.setFixedSize(400, 200)
        
        # 主布局
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("请输入Deepseek API密钥")
        title.setFont(QFont("Arial", 14))
        title.setAlignment(Qt.AlignCenter)
        
        # 输入框
        self.api_input = QLineEdit()
        self.api_input.setPlaceholderText("在此输入您的API密钥")
        self.api_input.setStyleSheet("padding: 8px;")
        
        # 验证按钮
        verify_button = QPushButton("验证")
        verify_button.clicked.connect(self.verify_api_key)
        verify_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        # 状态标签
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        
        # 添加到布局
        layout.addWidget(title)
        layout.addWidget(self.api_input)
        layout.addWidget(verify_button)
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def verify_api_key(self):
        """验证API密钥"""
        api_key = self.api_input.text().strip()
        if not api_key:
            self.status_label.setText("请输入API密钥")
            self.status_label.setStyleSheet("color: red;")
            return
            
        self.status_label.setText("正在验证...")
        self.status_label.setStyleSheet("color: gray;")
        
        # 创建验证线程
        self.validator = APIValidator(api_key)
        self.validator.validation_complete.connect(self.handle_validation_result)
        self.validator.start()
        
    def handle_validation_result(self, success, message):
        """处理验证结果"""
        if success:
            self.status_label.setText("验证成功！")
            self.status_label.setStyleSheet("color: green;")
            self.parent.api_key = self.api_input.text().strip()
            self.parent.switch_to_chat_window()
        else:
            self.status_label.setText(message)
            self.status_label.setStyleSheet("color: red;")

class ChatBubble(QFrame):
    """聊天气泡"""
    def __init__(self, text, is_user, timestamp, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                border-radius: 10px;
                padding: 10px;
                margin: 5px;
                max-width: 70%;
            }
        """)
        
        layout = QVBoxLayout()
        
        # 消息内容
        content = QLabel(text)
        content.setWordWrap(True)
        content.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
            }
        """)
        
        # 时间戳
        time_label = QLabel(timestamp)
        time_label.setStyleSheet("""
            QLabel {
                color: #888888;
                font-size: 10px;
            }
        """)
        time_label.setAlignment(Qt.AlignRight)
        
        # 设置气泡样式
        if is_user:
            self.setStyleSheet(self.styleSheet() + """
                QFrame {
                    background-color: #0084ff;
                    margin-left: auto;
                    margin-right: 0;
                }
            """)
            layout.addWidget(content)
            layout.addWidget(time_label)
        else:
            self.setStyleSheet(self.styleSheet() + """
                QFrame {
                    background-color: #e4e6eb;
                }
                QLabel {
                    color: black;
                }
            """)
            layout.addWidget(content)
            layout.addWidget(time_label)
            
        self.setLayout(layout)

class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.api_key = None
        
        # 主窗口设置
        self.setWindowTitle("桌面宠物聊天")
        self.setFixedSize(600, 800)
        
        # 使用堆叠布局
        self.stacked_widget = QStackedWidget()
        
        # 添加API验证窗口
        self.api_key_window = APIKeyWindow(self)
        self.stacked_widget.addWidget(self.api_key_window)
        
        # 添加聊天窗口
        self.chat_window = QWidget()
        self.init_chat_window()
        self.stacked_widget.addWidget(self.chat_window)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.stacked_widget)
        self.setLayout(main_layout)
        
        # 默认显示API验证窗口
        self.stacked_widget.setCurrentIndex(0)
        
    def init_chat_window(self):
        """初始化聊天窗口"""
        layout = QVBoxLayout()
        
        # 聊天记录区域
        self.chat_list = QListWidget()
        self.chat_list.setStyleSheet("""
            QListWidget {
                background-color: #f5f5f5;
                border: none;
            }
            QListWidget::item {
                border: none;
            }
        """)
        self.chat_list.setSpacing(5)
        
        # 输入区域
        input_layout = QHBoxLayout()
        
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("输入消息...")
        self.input_box.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 20px;
            }
        """)
        self.input_box.returnPressed.connect(self.send_message)
        
        send_button = QPushButton("发送")
        send_button.setStyleSheet("""
            QPushButton {
                background-color: #0084ff;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 20px;
            }
            QPushButton:hover {
                background-color: #0073e6;
            }
        """)
        send_button.clicked.connect(self.send_message)
        
        input_layout.addWidget(self.input_box)
        input_layout.addWidget(send_button)
        
        # 添加到布局
        layout.addWidget(self.chat_list)
        layout.addLayout(input_layout)
        
        self.chat_window.setLayout(layout)
        
    def switch_to_chat_window(self):
        """切换到聊天窗口"""
        self.stacked_widget.setCurrentIndex(1)
        
    def send_message(self):
        """发送消息"""
        message = self.input_box.text().strip()
        if not message:
            return
            
        # 添加用户消息
        self.add_message(message, is_user=True)
        self.input_box.clear()
        
        # 创建并启动工作线程
        self.worker = ChatWorker(message, self.api_key)
        self.worker.response_received.connect(self.handle_response)
        self.worker.error_occurred.connect(self.handle_error)
        self.worker.start()
            
    def handle_response(self, response):
        """处理API响应"""
        self.add_message(response, is_user=False)
        
    def handle_error(self, error):
        """处理错误"""
        QMessageBox.critical(self, "错误", error)
        
    def add_message(self, text, is_user):
        """添加消息到聊天记录"""
        # 创建气泡
        timestamp = time.strftime("%H:%M", time.localtime())
        bubble = ChatBubble(text, is_user, timestamp)
        
        # 创建列表项
        item = QListWidgetItem()
        item.setSizeHint(bubble.sizeHint())
        
        # 添加到列表
        self.chat_list.addItem(item)
        self.chat_list.setItemWidget(item, bubble)
        
        # 滚动到底部
        self.chat_list.scrollToBottom()
