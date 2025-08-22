# 智能桌面宠物 (Smart Desktop Pet)

一个功能丰富的桌面宠物应用程序，使用 PyQt5 开发，集成了 AI 聊天功能。宠物不仅可以在桌面上自由移动和变换表情，还能与您进行智能对话。

## ✨ 功能特点

### 🐕 桌面宠物功能
- **多种表情**：支持16种不同的表情切换
- **自动移动**：宠物会沿着屏幕边缘顺时针自动移动
- **拖拽交互**：可以用鼠标拖拽宠物到任意位置
- **智能行为**：启动后静止30秒，然后开始移动；被拖拽后会再次静止30秒
- **透明背景**：宠物具有透明背景，不会遮挡桌面内容
- **置顶显示**：始终显示在其他窗口之上

### 💬 AI聊天功能
- **智能对话**：集成 DeepSeek API，支持自然语言对话
- **聊天界面**：美观的聊天气泡界面
- **API管理**：支持多个API密钥的管理和验证
- **实时响应**：异步处理API请求，不阻塞界面

### 🎮 交互功能
- **左键点击**：随机切换表情
- **拖拽移动**：按住左键拖拽到想要的位置
- **右键菜单**：
  - 聊天：打开AI聊天窗口
  - 退出：关闭程序

## 🛠️ 系统要求

- **操作系统**：Windows/Linux/macOS
- **Python版本**：Python 3.6+
- **依赖库**：PyQt5, requests

## 📦 安装说明

### 1. 克隆项目
```bash
git clone <repository-url>
cd desktop_pet
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

或手动安装：
```bash
pip install PyQt5==5.15.9 requests==2.31.0
```

### 3. 准备API密钥（可选）
如果要使用AI聊天功能，需要获取 DeepSeek API 密钥：
1. 访问 [DeepSeek 官网](https://www.deepseek.com/)
2. 注册账号并获取API密钥
3. 在程序中添加和验证API密钥

## 🚀 使用方法

### 启动程序
```bash
python main.py
```

### 基本操作
1. **宠物交互**：
   - 点击宠物切换表情
   - 拖拽宠物移动位置
   - 右键打开菜单

2. **AI聊天**：
   - 右键选择"聊天"打开聊天窗口
   - 首次使用需要输入并验证API密钥
   - 在输入框中输入消息，按回车或点击发送

3. **API管理**：
   - 在聊天窗口点击设置按钮（⚙）
   - 可以添加、删除、验证多个API密钥

## 📁 项目结构

```
desktop_pet/
├── main.py              # 程序入口
├── pet.py               # 桌面宠物核心类
├── chat_window.py       # AI���天窗口
├── requirements.txt     # 依赖列表
├── data/               # 表情图片文件夹
│   ├── 1.png
│   ├── 2.png
│   ├── ...
│   └── 16.png
├── api_keys.json       # API密钥存储文件（自动生成）
└── README.md           # 项目说明
```

## ⚙️ 自定义配置

### 修改宠物行为
在 `pet.py` 中可以调整以下参数：

```python
# 移动速度
self.move_speed = 1  # 像素/帧

# 移动间隔
self.move_timer.start(30)  # 毫秒

# 静止时间
self.start_timer.start(30000)  # 毫秒

# 宠物大小
scaled_pixmap = pixmap.scaled(90, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
```

### 更换表情图片
1. 将新的PNG图片放入 `data/` 文件夹
2. 图片会自动缩放到90x90像素
3. 支持透明背景的PNG格式
4. 程序会自动加载所有PNG文件

### AI聊天设置
在 `chat_window.py` 中可以修改：

```python
# AI角色设定
"content": "你是一个幽默风趣的AI助手，请用轻松幽默的方式回答用户问题"

# 响应参数
"temperature": 0.7,    # 创造性程度
"max_tokens": 200      # 最大回复长度
```

## 🔧 技术实现

### 核心技术栈
- **GUI框架**：PyQt5
- **HTTP请求**：requests
- **多线程**：QThread（用于API请求和验证）
- **��据存储**：JSON文件

### 关键特性
- **无边框窗口**：`Qt.FramelessWindowHint`
- **窗口置顶**：`Qt.WindowStaysOnTopHint`
- **透明背景**：`Qt.WA_TranslucentBackground`
- **异步处理**：使用QThread处理API请求
- **事件处理**：鼠标点击、拖拽、右键菜单

### 移动算法
宠物沿屏幕边缘顺时针移动：
1. 右边缘 → 上边缘
2. 上边缘 → 左边缘  
3. 左边缘 → 下边缘
4. 下边缘 → 右边缘

## 🐛 故障排除

### 常见问题

**Q: 程序无法启动**
- 检查Python版本是否为3.6+
- 确认已安装所有依赖：`pip install -r requirements.txt`
- 检查是否有权限问题

**Q: 宠物不显示**
- 确认 `data/` 文件夹存在且包含PNG图片
- 检查图片文件是否损坏
- 查看控制台是否有错误信息

**Q: 无法拖拽宠物**
- 确保鼠标左键功能正常
- 检查是否有其他程序占用鼠标事件
- 重启程序尝试

**Q: AI聊天功能无法使用**
- 检查网络连接是否正常
- 确认API密钥是否有效
- 查看API配额是否用完
- 检查防火墙设置

**Q: API验证失败**
- 确认API密钥格���正确
- 检查API密钥是否过期
- 验证网络是否能访问DeepSeek API

### 调试模式
在代码中添加调试信息：
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🔒 隐私说明

- API密钥存储在本地 `api_keys.json` 文件中
- 聊天记录不会被保存
- 所有网络请求仅发送到DeepSeek API
- 不收集任何个人信息

## 📄 许可证

本项目仅供学习和个人使用。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进项目！

## 📞 支持

如果遇到问题或有建议，请：
1. 查看故障排除部分
2. 检查已有的Issues
3. 创建新的Issue描述问题

---

**享受与您的智能桌面宠物的互动时光！** 🎉