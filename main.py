import sys
import time
from datetime import datetime
from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget, QMessageBox, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QProgressBar, QWidget
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal

from gui_simple import MainPage, SettingsPage, BufferPage, RegisterPage, StatusPage
from serial_handler import SerialHandler
from modbus_slave import ModbusSlave
from logger import logger
from config_manager import config_manager
from auth_manager import AuthManager


class MinimizedWindow(QWidget):
    """最小化窗口"""

    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.setWindowTitle("扫码枪_Modbus转接头")
        self.setFixedSize(400, 180)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        
        self.init_ui()

    def init_ui(self):
        # 主布局
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # 标题栏
        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)
        
        title_label = QLabel("扫码枪_Modbus转接头")
        title_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #333;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # 图钉按钮
        self.pin_btn = QPushButton("📌")
        self.pin_btn.setFixedSize(22, 22)
        self.pin_btn.setCheckable(True)
        self.pin_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                border: none;
                background: transparent;
            }
            QPushButton:checked {
                background: #e0e0e0;
                border-radius: 3px;
            }
        """)
        self.pin_btn.clicked.connect(self.toggle_always_on_top)
        title_layout.addWidget(self.pin_btn)
        
        # 关闭按钮
        close_btn = QPushButton("×")
        close_btn.setFixedSize(22, 22)
        close_btn.setStyleSheet("""
            QPushButton {
                color: #666;
                font-weight: bold;
                font-size: 14px;
                border: none;
                background: transparent;
            }
            QPushButton:hover {
                color: #ff0000;
                background: #f0f0f0;
                border-radius: 3px;
            }
        """)
        close_btn.clicked.connect(self.close_window)
        title_layout.addWidget(close_btn)
        
        layout.addLayout(title_layout)

        # 内容区域（左右布局）
        content_layout = QHBoxLayout()
        content_layout.setSpacing(15)

        # 左侧区域
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)

        # 指示灯区域
        indicator_group = QHBoxLayout()
        indicator_group.setSpacing(10)
        
        indicator_label = QLabel("指示灯:")
        indicator_label.setStyleSheet("font-size: 11px; color: #666;")
        indicator_group.addWidget(indicator_label)
        
        self.indicators = []
        for i in range(8):
            indicator = QLabel()
            indicator.setFixedSize(14, 14)
            indicator.setStyleSheet("background-color: #999; border-radius: 7px;")
            self.indicators.append(indicator)
            indicator_group.addWidget(indicator)
        
        indicator_group.addStretch()
        left_layout.addLayout(indicator_group)

        # 当前字符串
        string_group = QHBoxLayout()
        string_group.setSpacing(5)
        
        string_label = QLabel("字符串:")
        string_label.setStyleSheet("font-size: 11px; color: #666; width: 45px;")
        string_group.addWidget(string_label)
        
        self.string_value = QLabel("--")
        self.string_value.setStyleSheet("font-size: 11px; color: #333; font-family: monospace;")
        self.string_value.setMaximumWidth(180)
        string_group.addWidget(self.string_value)
        
        string_group.addStretch()
        left_layout.addLayout(string_group)

        # 串口状态
        status_layout = QHBoxLayout()
        status_layout.setSpacing(20)
        
        # 输入串口
        input_layout = QHBoxLayout()
        input_layout.setSpacing(4)
        input_label = QLabel("输入:")
        input_label.setStyleSheet("font-size: 11px; color: #666; width: 30px;")
        self.input_status = QLabel("未连接")
        self.input_status.setStyleSheet("font-size: 11px; color: #ff4444;")
        input_layout.addWidget(input_label)
        input_layout.addWidget(self.input_status)
        status_layout.addLayout(input_layout)
        
        # 输出串口
        output_layout = QHBoxLayout()
        output_layout.setSpacing(4)
        output_label = QLabel("输出:")
        output_label.setStyleSheet("font-size: 11px; color: #666; width: 30px;")
        self.output_status = QLabel("未连接")
        self.output_status.setStyleSheet("font-size: 11px; color: #ff4444;")
        output_layout.addWidget(output_label)
        output_layout.addWidget(self.output_status)
        status_layout.addLayout(output_layout)
        
        status_layout.addStretch()
        left_layout.addLayout(status_layout)

        # 操作按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        restore_btn = QPushButton("恢复")
        restore_btn.setFixedSize(65, 24)
        restore_btn.setStyleSheet("""
            QPushButton {
                font-size: 11px;
                border: 1px solid #ccc;
                border-radius: 3px;
                background: #f8f8f8;
            }
            QPushButton:hover {
                background: #e8e8e8;
            }
        """)
        restore_btn.clicked.connect(self.restore_window)
        btn_layout.addWidget(restore_btn)
        
        start_btn = QPushButton("启动")
        start_btn.setFixedSize(65, 24)
        start_btn.setStyleSheet("""
            QPushButton {
                font-size: 11px;
                border: none;
                border-radius: 3px;
                background: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background: #45a049;
            }
        """)
        start_btn.clicked.connect(self.start_gateway)
        btn_layout.addWidget(start_btn)
        
        stop_btn = QPushButton("停止")
        stop_btn.setFixedSize(65, 24)
        stop_btn.setStyleSheet("""
            QPushButton {
                font-size: 11px;
                border: none;
                border-radius: 3px;
                background: #f44336;
                color: white;
            }
            QPushButton:hover {
                background: #da190b;
            }
        """)
        stop_btn.clicked.connect(self.stop_gateway)
        btn_layout.addWidget(stop_btn)
        
        btn_layout.addStretch()
        left_layout.addLayout(btn_layout)

        content_layout.addLayout(left_layout)

        # 右侧区域 - 寄存器40001显示
        right_layout = QVBoxLayout()
        right_layout.setSpacing(5)
        
        register_label = QLabel("寄存器40001")
        register_label.setStyleSheet("font-size: 11px; color: #666;")
        register_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(register_label)
        
        self.register_value = QLabel("--")
        self.register_value.setStyleSheet("""
            QLabel {
                font-size: 48px;
                font-weight: bold;
                color: #4CAF50;
                background-color: #f5f5f5;
                border: 2px solid #4CAF50;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        self.register_value.setAlignment(Qt.AlignCenter)
        self.register_value.setFixedSize(100, 100)
        right_layout.addWidget(self.register_value)
        
        right_layout.addStretch()
        content_layout.addLayout(right_layout)

        layout.addLayout(content_layout)

        # 设置窗口样式
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        
        self.setLayout(layout)

    def update_indicators(self, register_value):
        """更新指示灯状态"""
        for i, indicator in enumerate(self.indicators):
            if register_value == i + 1:
                indicator.setStyleSheet("background-color: #4CAF50; border-radius: 7px;")
            else:
                indicator.setStyleSheet("background-color: #999; border-radius: 7px;")

    def update_string(self, text):
        """更新当前字符串"""
        if not text:
            self.string_value.setText("--")
        else:
            display_text = text[:30] + "..." if len(text) > 30 else text
            self.string_value.setText(display_text)

    def update_input_status(self, status):
        """更新输入串口状态"""
        if "已连接" in status:
            color = "#4CAF50"
            display_status = "已连接"
        elif "异常" in status:
            color = "#ff4444"
            display_status = "异常"
        else:
            color = "#ff4444"
            display_status = "未连接"
        
        self.input_status.setStyleSheet(f"font-size: 11px; color: {color};")
        self.input_status.setText(display_status)

    def update_output_status(self, status):
        """更新输出串口状态"""
        if "已连接" in status:
            color = "#4CAF50"
            display_status = "已连接"
        elif "异常" in status:
            color = "#ff4444"
            display_status = "异常"
        else:
            color = "#ff4444"
            display_status = "未连接"
        
        self.output_status.setStyleSheet(f"font-size: 11px; color: {color};")
        self.output_status.setText(display_status)

    def update_register_value(self, value):
        """更新寄存器40001的值"""
        self.register_value.setText(str(value))

    def toggle_always_on_top(self):
        """切换窗口置顶状态"""
        if self.pin_btn.isChecked():
            self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        else:
            self.setWindowFlags(Qt.FramelessWindowHint)
        self.show()

    def restore_window(self):
        """恢复主窗口"""
        if self.parent:
            self.parent.show()
        self.close()

    def close_window(self):
        """关闭最小化窗口（恢复主窗口）"""
        self.restore_window()

    def start_gateway(self):
        """启动网关"""
        if self.parent and hasattr(self.parent, 'start_gateway'):
            self.parent.start_gateway()

    def stop_gateway(self):
        """停止网关"""
        if self.parent and hasattr(self.parent, 'stop_gateway'):
            self.parent.stop_gateway()

    def mousePressEvent(self, event):
        """鼠标按下事件，用于拖动窗口"""
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        """鼠标移动事件，用于拖动窗口"""
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()


class LoginDialog(QDialog):
    """登录对话框"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("登录")
        self.resize(350, 300)
        self.setModal(True)

        self.auth_manager = AuthManager()

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 40, 30, 30)

        title_label = QLabel("扫码枪_Modbus转接头")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        title_label.setAlignment(Qt.AlignCenter)

        username_layout = QHBoxLayout()
        self.username_label = QLabel("用户名:")
        self.username_label.setFixedWidth(60)
        self.username_input = QLineEdit()
        self.username_input.setText(self.auth_manager.get_username())
        username_layout.addWidget(self.username_label)
        username_layout.addWidget(self.username_input)

        password_layout = QHBoxLayout()
        self.password_label = QLabel("密码:")
        self.password_label.setFixedWidth(60)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(self.password_label)
        password_layout.addWidget(self.password_input)

        button_layout = QVBoxLayout()
        button_layout.setSpacing(10)
        self.login_button = QPushButton("登录")
        self.login_button.setFixedHeight(35)
        self.login_button.clicked.connect(self.handle_login)
        button_layout.addWidget(self.login_button)

        self.trial_button = QPushButton("试用模式（2小时）")
        self.trial_button.setFixedHeight(35)
        self.trial_button.clicked.connect(self.handle_trial)
        button_layout.addWidget(self.trial_button)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: red; font-size: 12px;")
        self.status_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(QWidget())
        layout.addLayout(username_layout)
        layout.addLayout(password_layout)
        layout.addWidget(QWidget())
        layout.addLayout(button_layout)
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        if self.auth_manager.login(username, password):
            logger.info(f"用户登录成功: {username}")
            self.accept()
        else:
            self.status_label.setText("用户名或密码错误，请重试")
            logger.warning(f"登录失败：用户名或密码错误")

    def handle_trial(self):
        self.auth_manager.start_trial()
        logger.info("进入试用模式")
        self.accept()


class UserSettingsDialog(QDialog):
    """用户设置对话框"""

    def __init__(self, auth_manager):
        super().__init__()
        self.setWindowTitle("用户设置")
        self.resize(350, 350)
        self.setModal(True)

        self.auth_manager = auth_manager

        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(30, 30, 30, 20)

        title_label = QLabel("用户设置")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")

        username_layout = QHBoxLayout()
        self.username_label = QLabel("用户名:")
        self.username_label.setFixedWidth(70)
        self.username_input = QLineEdit()
        self.username_input.setText(self.auth_manager.get_username())
        username_layout.addWidget(self.username_label)
        username_layout.addWidget(self.username_input)

        old_password_layout = QHBoxLayout()
        self.old_password_label = QLabel("原密码:")
        self.old_password_label.setFixedWidth(70)
        self.old_password_input = QLineEdit()
        self.old_password_input.setEchoMode(QLineEdit.Password)
        old_password_layout.addWidget(self.old_password_label)
        old_password_layout.addWidget(self.old_password_input)

        new_password_layout = QHBoxLayout()
        self.new_password_label = QLabel("新密码:")
        self.new_password_label.setFixedWidth(70)
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.Password)
        new_password_layout.addWidget(self.new_password_label)
        new_password_layout.addWidget(self.new_password_input)

        confirm_layout = QHBoxLayout()
        self.confirm_password_label = QLabel("确认新密码:")
        self.confirm_password_label.setFixedWidth(70)
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        confirm_layout.addWidget(self.confirm_password_label)
        confirm_layout.addWidget(self.confirm_password_input)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: red; font-size: 12px;")
        self.status_label.setAlignment(Qt.AlignCenter)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        self.save_button = QPushButton("保存")
        self.save_button.setFixedSize(100, 30)
        self.save_button.clicked.connect(self.handle_save)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFixedSize(100, 30)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.setAlignment(Qt.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(QWidget())
        layout.addLayout(username_layout)
        layout.addLayout(old_password_layout)
        layout.addLayout(new_password_layout)
        layout.addLayout(confirm_layout)
        layout.addWidget(QWidget())
        layout.addWidget(self.status_label)
        layout.addWidget(QWidget())
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def handle_save(self):
        username = self.username_input.text().strip()
        old_password = self.old_password_input.text()
        new_password = self.new_password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not username:
            self.status_label.setText("用户名不能为空")
            return

        if new_password and new_password != confirm_password:
            self.status_label.setText("两次输入的新密码不一致")
            return

        if new_password:
            if not old_password:
                self.status_label.setText("请输入原密码")
                return

            if not self.auth_manager.set_password(old_password, new_password):
                self.status_label.setText("原密码错误")
                return

        current_username = self.auth_manager.get_username()
        if username != current_username:
            self.auth_manager.set_username(username)

        logger.info(f"用户设置已更新: {username}")
        QMessageBox.information(self, "成功", "用户设置已保存")
        self.accept()


class SessionMonitor(QThread):
    """会话监控线程"""
    timeout = pyqtSignal()
    time_updated = pyqtSignal(str)

    def __init__(self, auth_manager):
        super().__init__()
        self.auth_manager = auth_manager
        self.running = True

    def run(self):
        while self.running:
            remaining = self.auth_manager.get_remaining_time()
            if remaining is not None:
                hours = remaining.seconds // 3600
                minutes = (remaining.seconds % 3600) // 60
                seconds = remaining.seconds % 60
                self.time_updated.emit(f"剩余时间: {hours:02d}:{minutes:02d}:{seconds:02d}")

            if not self.auth_manager.check_session_valid():
                self.timeout.emit()
                break

            time.sleep(1)

    def stop(self):
        self.running = False


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("扫码枪_Modbus转接头")
        self.setMinimumSize(900, 700)

        self.auth_manager = AuthManager()
        self.session_monitor = None
        self.always_on_top = False

        self.serial_handler = SerialHandler()
        self.modbus_slave = ModbusSlave()

        self.setup_signals()
        self.init_ui()
        self.is_running = False

        logger.info("应用程序启动")

    def setup_signals(self):
        self.serial_handler.data_received.connect(self.on_input_data_received)
        self.serial_handler.error_occurred.connect(self.on_input_error)
        self.serial_handler.status_changed.connect(self.on_input_status_changed)
        self.serial_handler.string_parsed.connect(self.on_string_parsed)
        self.serial_handler.connection_lost.connect(self.on_connection_lost)

        self.modbus_slave.data_received.connect(self.on_modbus_data_received)
        self.modbus_slave.data_sent.connect(self.on_modbus_data_sent)
        self.modbus_slave.error_occurred.connect(self.on_output_error)
        self.modbus_slave.status_changed.connect(self.on_output_status_changed)
        self.modbus_slave.connection_lost.connect(self.on_connection_lost)

    def init_ui(self):
        # 创建主布局
        main_layout = QVBoxLayout()
        
        # 顶部工具栏
        toolbar = QHBoxLayout()
        toolbar.addStretch()
        
        self.pin_btn = QPushButton("📌")
        self.pin_btn.setFixedSize(30, 30)
        self.pin_btn.setCheckable(True)
        self.pin_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                border: none;
                background: transparent;
            }
            QPushButton:checked {
                background: #e0e0e0;
                border-radius: 4px;
            }
        """)
        self.pin_btn.clicked.connect(self.toggle_always_on_top)
        toolbar.addWidget(self.pin_btn)
        
        self.minimize_btn = QPushButton("最小化")
        self.minimize_btn.clicked.connect(self.show_minimized_window)
        toolbar.addWidget(self.minimize_btn)
        
        self.help_btn = QPushButton("帮助")
        self.help_btn.clicked.connect(self.show_help)
        toolbar.addWidget(self.help_btn)
        
        self.exit_btn = QPushButton("退出")
        self.exit_btn.clicked.connect(self.exit_application)
        toolbar.addWidget(self.exit_btn)
        
        main_layout.addLayout(toolbar)
        
        # 标签页
        self.tabs = QTabWidget()

        self.main_page = MainPage(self)
        self.tabs.addTab(self.main_page, "主画面")

        self.settings_page = SettingsPage(self)
        self.tabs.addTab(self.settings_page, "设置")

        self.buffer_page = BufferPage(self)
        self.tabs.addTab(self.buffer_page, "缓冲监视")

        self.register_page = RegisterPage(self)
        self.tabs.addTab(self.register_page, "寄存器")

        self.status_page = StatusPage(self)
        self.tabs.addTab(self.status_page, "状态")

        main_layout.addWidget(self.tabs)
        
        # 设置中央部件
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def start_session_monitor(self):
        """启动会话监控（试用模式）"""
        if self.auth_manager.trial_mode:
            self.session_monitor = SessionMonitor(self.auth_manager)
            self.session_monitor.timeout.connect(self.on_session_timeout)
            self.session_monitor.time_updated.connect(self.update_trial_time)
            self.session_monitor.start()

    def update_trial_time(self, time_str):
        """更新试用时间显示（所有页面）"""
        self.main_page.update_trial_time(time_str)
        self.settings_page.update_trial_time(time_str)
        self.buffer_page.update_trial_time(time_str)
        self.register_page.update_trial_time(time_str)
        self.status_page.update_trial_time(time_str)

    def on_session_timeout(self):
        """会话超时处理"""
        logger.warning("会话超时，自动退出")
        QMessageBox.warning(self, "会话超时", "试用时间已用完，请重新登录")
        self.stop_gateway()
        self.close()

    def start_gateway(self):
        config = self.settings_page.get_config()

        input_port = config["input_serial"]["port"]
        output_port = config["output_serial"]["port"]
        if input_port == output_port:
            QMessageBox.critical(self, "错误", "输入串口和输出串口不能相同！")
            logger.error("启动失败：输入串口和输出串口相同")
            return

        reconnect_config = config.get("reconnect", {})
        rate_limit_config = config.get("rate_limit", {})

        self.serial_handler.set_serial_params(
            port=input_port,
            baudrate=config["input_serial"]["baudrate"],
            bytesize=config["input_serial"]["bytesize"],
            parity=config["input_serial"]["parity"],
            stopbits=config["input_serial"]["stopbits"]
        )
        self.serial_handler.set_receive_mode(
            mode=config["input_serial"]["receive_mode"],
            delimiter=config["input_serial"]["delimiter"],
            fixed_length=config["input_serial"]["fixed_length"]
        )
        self.serial_handler.set_update_interval(config["update_interval"])

        self.modbus_slave.set_serial_params(
            port=output_port,
            baudrate=config["output_serial"]["baudrate"],
            bytesize=config["output_serial"]["bytesize"],
            parity=config["output_serial"]["parity"],
            stopbits=config["output_serial"]["stopbits"]
        )
        self.modbus_slave.set_slave_address(config["output_serial"]["slave_address"])
        self.modbus_slave.set_rate_limit(
            enabled=rate_limit_config.get("enabled", True),
            min_interval=rate_limit_config.get("min_interval", 0.05)
        )

        if not self.serial_handler.start():
            logger.error(f"输入串口{input_port}启动失败")
            return

        if not self.modbus_slave.start():
            self.serial_handler.stop()
            logger.error(f"输出串口{output_port}启动失败")
            return

        self.is_running = True
        self.main_page.set_running_state(True)
        self.main_page.update_system_status("运行中")

        logger.info(f"网关启动成功 - 输入:{input_port}, 输出:{output_port}")
        QMessageBox.information(self, "成功", "网关已启动")

    def stop_gateway(self):
        self.serial_handler.stop()
        self.modbus_slave.stop()

        self.is_running = False
        self.main_page.set_running_state(False)
        self.main_page.update_system_status("已停止")
        self.main_page.update_input_status("已断开")
        self.main_page.update_output_status("已断开")

        if self.session_monitor:
            self.session_monitor.stop()
            self.session_monitor.wait()

        logger.info("网关已停止")

    def show_user_settings(self):
        """显示用户设置对话框"""
        dialog = UserSettingsDialog(self.auth_manager)
        dialog.exec_()
    
    def show_help(self):
        """显示帮助文档"""
        import webbrowser
        import os
        help_path = os.path.abspath("help.html")
        if os.path.exists(help_path):
            webbrowser.open(f"file:///{help_path}")
        else:
            QMessageBox.warning(self, "错误", "帮助文档未找到")
    
    def exit_application(self):
        """退出应用程序"""
        if QMessageBox.question(self, "确认退出", "确定要退出程序吗？", 
                                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            if self.is_running:
                self.stop_gateway()
            logger.info("应用程序退出")
            QApplication.quit()
    
    def toggle_always_on_top(self):
        """切换窗口置顶状态"""
        self.always_on_top = not self.always_on_top
        if self.always_on_top:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
            logger.info("窗口置顶已启用")
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
            logger.info("窗口置顶已禁用")
        self.show()
    
    def show_minimized_window(self):
        """显示最小化窗口"""
        try:
            self.minimized_window = MinimizedWindow(self)
            
            # 同步当前数据状态到最小化窗口
            # 同步字符串
            current_string = ""
            if hasattr(self.main_page, 'get_current_string'):
                try:
                    current_string = self.main_page.get_current_string()
                except Exception as e:
                    logger.error(f"获取当前字符串失败: {e}")
            self.minimized_window.update_string(current_string)
            
            # 同步寄存器值（get_registers返回列表）
            register_value = 99
            if hasattr(self.modbus_slave, 'get_registers'):
                try:
                    registers = self.modbus_slave.get_registers()
                    if isinstance(registers, list) and len(registers) > 0:
                        register_value = registers[0]
                except Exception as e:
                    logger.error(f"获取寄存器失败: {e}")
            self.minimized_window.update_register_value(register_value)
            
            # 同步指示灯
            self.minimized_window.update_indicators(register_value)
            
            # 同步串口状态
            input_status = "未连接"
            if hasattr(self.main_page, 'get_input_status'):
                try:
                    input_status = self.main_page.get_input_status()
                except Exception as e:
                    logger.error(f"获取输入状态失败: {e}")
            self.minimized_window.update_input_status(input_status)
            
            output_status = "未连接"
            if hasattr(self.main_page, 'get_output_status'):
                try:
                    output_status = self.main_page.get_output_status()
                except Exception as e:
                    logger.error(f"获取输出状态失败: {e}")
            self.minimized_window.update_output_status(output_status)
            
            self.minimized_window.show()
            self.hide()
        except Exception as e:
            logger.error(f"显示最小化窗口失败: {e}")
            QMessageBox.critical(self, "错误", f"显示最小化窗口失败: {str(e)}")

    def save_config(self):
        config = self.settings_page.get_config()
        if config_manager.save_config(config):
            logger.info("配置已保存")
            QMessageBox.information(self, "成功", "配置已保存")
        else:
            logger.error("配置保存失败")
            QMessageBox.warning(self, "警告", "配置保存失败")

    def send_test_data(self, data):
        if not self.is_running:
            QMessageBox.warning(self, "警告", "请先启动网关！")
            return

        config = self.settings_page.get_config()
        if config["input_serial"]["receive_mode"] == "delimiter":
            delimiter = config["input_serial"]["delimiter"]
            delimiter = delimiter.encode().decode('unicode_escape')
            data = data + delimiter

        if self.serial_handler.send_test_data(data):
            logger.debug(f"测试数据发送: {data}")
            QMessageBox.information(self, "成功", "测试数据已发送")

    def on_input_data_received(self, timestamp, hex_data, decoded_str):
        self.buffer_page.add_input_data(timestamp, hex_data, decoded_str)
        logger.debug(f"接收数据: {decoded_str}")

    def on_input_error(self, error_msg):
        logger.error(f"输入串口错误: {error_msg}")
        QMessageBox.critical(self, "输入串口错误", error_msg)
        self.main_page.update_input_status("异常", is_error=True)

    def on_input_status_changed(self, status):
        is_error = "异常" in status
        self.main_page.update_input_status(status, is_error=is_error)
        
        # 更新最小化窗口
        if hasattr(self, 'minimized_window') and self.minimized_window:
            self.minimized_window.update_input_status(status)
        
        if "重连中" not in status:
            logger.info(f"输入串口状态: {status}")

    def on_string_parsed(self, text):
        preset_strings = self.status_page.get_preset_strings()

        register_value = 99
        for i in range(7, -1, -1):
            preset = preset_strings[i]
            if preset and preset in text:
                register_value = i + 1
                break

        self.main_page.update_string(text)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.main_page.update_last_update(timestamp)

        self.main_page.update_indicators(register_value)
        self.buffer_page.update_result(text)

        self.modbus_slave.update_registers(text, register_value)
        registers = self.modbus_slave.get_registers()
        self.register_page.update_registers(registers)

        self.status_page.update_status(text, register_value)
        self.status_page.update_indicators(register_value)

        # 更新最小化窗口
        if hasattr(self, 'minimized_window') and self.minimized_window:
            self.minimized_window.update_indicators(register_value)
            self.minimized_window.update_string(text)
            self.minimized_window.update_register_value(register_value)

        logger.info(f"数据处理完成: {text} -> 物料代码{register_value}")

    def on_modbus_data_received(self, timestamp, hex_data):
        self.buffer_page.add_output_data(timestamp, "rx", hex_data)
        logger.debug(f"Modbus接收: {hex_data}")

    def on_modbus_data_sent(self, timestamp, hex_data):
        self.buffer_page.add_output_data(timestamp, "tx", hex_data)
        logger.debug(f"Modbus发送: {hex_data}")

    def on_output_error(self, error_msg):
        logger.error(f"输出串口错误: {error_msg}")
        QMessageBox.critical(self, "输出串口错误", error_msg)
        self.main_page.update_output_status("异常", is_error=True)

    def on_output_status_changed(self, status):
        is_error = "异常" in status
        self.main_page.update_output_status(status, is_error=is_error)
        
        # 更新最小化窗口
        if hasattr(self, 'minimized_window') and self.minimized_window:
            self.minimized_window.update_output_status(status)
        
        if "重连中" not in status:
            logger.info(f"输出串口状态: {status}")

    def on_connection_lost(self):
        logger.warning("检测到连接断开，尝试重连...")

    def closeEvent(self, event):
        if self.is_running:
            self.stop_gateway()
        logger.info("应用程序关闭")
        event.accept()


def main():
    app = QApplication(sys.argv)

    login_dialog = LoginDialog()
    if login_dialog.exec_() != QDialog.Accepted:
        logger.info("用户取消登录，退出程序")
        sys.exit(0)

    window = MainWindow()
    window.start_session_monitor()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()