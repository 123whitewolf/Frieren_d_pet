import sys
import random
import os
from PyQt5.QtWidgets import QLabel, QMenu, QAction
from PyQt5.QtGui import QPixmap, QCursor, QPainter
from PyQt5.QtCore import Qt, QTimer, QPoint, QThread, pyqtSignal
from chat_window import ChatWindow

class TextListener(QThread):
    """文本对话线程"""
    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.running = True
        self.api_key = None
        self.conversation_history = []
        self.style = "幽默"

    def set_api_key(self, api_key):
        self.api_key = api_key

    def run(self):
        print("文本对话线程启动")
        while self.running:
            try:
                if not self.api_key:
                    self.error_occurred.emit("未设置API密钥")
                    continue
                
                # 模拟对话
                if len(self.conversation_history) == 0:
                    response = "你好！我是你的幽默助手，有什么可以帮你的吗？"
                else:
                    response = self.generate_response()
                
                self.response_received.emit(response)
                self.sleep(1)  # 防止CPU占用过高
                
            except Exception as e:
                error_msg = f"发生错误: {str(e)}"
                print(error_msg)
                self.error_occurred.emit(error_msg)

    def generate_response(self):
        """调用deepseek API生成回复"""
        import requests
        
        try:
            # API端点
            url = "https://api.deepseek.com/v1/chat/completions"
            
            # 请求头
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            # 构建请求体
            data = {
                "model": "deepseek-chat",
                "messages": [{
                    'role': 'system',
                    'content': f'你是一个幽默风趣的AI助手，请用轻松幽默的方式回答用户问题。当前风格：{self.style}'
                }] + self.conversation_history,
                "temperature": 0.7,
                "max_tokens": 200
            }
            
            # 发送请求
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except Exception as e:
            self.error_occurred.emit(f"API调用失败: {str(e)}")
            return "抱歉，我暂时无法回答这个问题"

    def stop(self):
        self.running = False

    def add_message(self, message):
        """添加用户消息到对话历史"""
        self.conversation_history.append({
            'role': 'user',
            'content': message
        })

class SimpleDesktopPet(QLabel):
    def __init__(self):
        super().__init__()
        # 加载图片
        self.expressions = self.load_images()
        if not self.expressions:
            raise FileNotFoundError("未找到任何图片文件")  
        self.init_ui()
        self.init_interaction()
        
    def load_images(self):
        """加载data目录下的所有png图片"""
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        return [
            os.path.join(data_dir, f)
            for f in os.listdir(data_dir)
            if f.lower().endswith(".png")
        ]
        
    def init_ui(self):
        """初始化界面"""
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setCursor(Qt.PointingHandCursor)
        
        # 设置初始表情
        self.change_expression()
        
        # 设置初始位置在屏幕右下角，距离底部100像素
        screen = self.screen().availableGeometry()
        x = screen.width() - self.width() - 50
        y = screen.height() - self.height() - 100
        self.move(x, y)
        self.show()
        
    def init_interaction(self):
        """初始化交互功能"""
        # 拖拽相关
        self.dragging = False
        self.offset = QPoint()
        
        # 自动移动相关
        self.move_direction = 1  # 1: 向右, -1: 向左
        self.move_speed = 1
        self.move_timer = QTimer(self)
        self.move_timer.timeout.connect(self.auto_move)
        
        # 初始静止30秒
        self.start_timer = QTimer(self)
        self.start_timer.setSingleShot(True)
        self.start_timer.timeout.connect(self.start_moving)
        self.start_timer.start(30000)  # 30秒后开始移动
        
    def change_expression(self):
        """随机切换表情"""
        expression = random.choice(self.expressions)
        pixmap = QPixmap(expression)
        
        if pixmap.isNull():
            raise ValueError(f"无法加载图片: {expression}")
            
        # 缩放图片到70x70
        scaled_pixmap = pixmap.scaled(90, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(scaled_pixmap)
        self.resize(90, 90)
        
    def start_moving(self):
        """开始移动"""
        self.move_timer.start(30)  # 30ms移动一次
        
    def stop_moving(self):
        """停止移动"""
        self.move_timer.stop()
        
    def auto_move(self):
        """自动移动 - 绕屏幕四周运动"""
        current_pos = self.pos()
        screen_rect = self.screen().availableGeometry()
        
        # 定义移动方向：0=右，1=上，2=左，3=下
        if not hasattr(self, 'move_state'):
            self.move_state = 0
            
        if self.move_state == 0:  # 向右移动
            new_x = current_pos.x() + self.move_speed
            if new_x + self.width() >= screen_rect.width():
                self.move_state = 1  # 转向向上
                new_x = screen_rect.width() - self.width()
            self.move(new_x, current_pos.y())
            
        elif self.move_state == 1:  # 向上移动
            new_y = current_pos.y() - self.move_speed
            if new_y <= 0:
                self.move_state = 2  # 转向向左
                new_y = 0
            self.move(current_pos.x(), new_y)
            
        elif self.move_state == 2:  # 向左移动
            new_x = current_pos.x() - self.move_speed
            if new_x <= 0:
                self.move_state = 3  # 转向向下
                new_x = 0
            self.move(new_x, current_pos.y())
            
        elif self.move_state == 3:  # 向下移动
            new_y = current_pos.y() + self.move_speed
            if new_y + self.height() >= screen_rect.height():
                self.move_state = 0  # 转向向右
                new_y = screen_rect.height() - self.height()
            self.move(current_pos.x(), new_y)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.offset = event.pos()
            self.stop_moving()  # 停止移动
            self.mouse_press_pos = event.pos()  # 记录点击位置
            self.is_click = True  # 初始假设是点击
            
    def mouseMoveEvent(self, event):
        if self.dragging:
            self.move(self.mapToParent(event.pos() - self.offset))
            # 如果移动距离超过5像素，则认为是拖动
            if (event.pos() - self.mouse_press_pos).manhattanLength() > 5:
                self.is_click = False
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = False
            # 如果是点击且移动距离小于5像素
            if self.is_click and (event.pos() - self.mouse_press_pos).manhattanLength() < 5:
                self.change_expression()  # 仅在点击时改变表情
            # 30秒后重新开始移动
            self.start_timer.start(30000)
            
    def contextMenuEvent(self, event):
        """右键菜单"""
        menu = QMenu(self)
        
        # 添加聊天菜单项
        chat_action = QAction("聊天", self)
        chat_action.triggered.connect(self.open_chat_window)
        menu.addAction(chat_action)
        
        # 添加退出菜单项
        exit_action = menu.addAction("退出")
        
        action = menu.exec_(self.mapToGlobal(event.pos()))
        if action == exit_action:
            sys.exit()
            
    def open_chat_window(self):
        """打开聊天窗口"""
        if not hasattr(self, 'chat_window'):
            self.chat_window = ChatWindow()
        self.chat_window.show()
        
    def handle_response(self, text):
        """处理deepseek的回复"""
        print(f"AI回复: {text}")
        # 更新对话历史
        self.text_listener.add_message(text)
            
    def handle_error(self, error):
        """处理错误"""
        print(f"错误: {error}")
