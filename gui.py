import json
import sys
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QComboBox, QLineEdit, QSpinBox, QTabWidget, QTextEdit,
                             QPlainTextEdit, QGroupBox, QGridLayout, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor

from serial_handler import SerialHandler
from modbus_slave import ModbusSlave


class MainPage(QWidget):
    """主画面 - 显示关键信息和控制按钮"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title = QLabel("字符串转Modbus网关")
        title.setAlignment(Qt.AlignCenter)
        title_font = QFont("Microsoft YaHei", 18, QFont.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # 当前识别字符串显示区域
        string_group = QGroupBox("当前识别字符串")
        string_layout = QVBoxLayout()
        
        self.current_string_label = QLabel("--")
        self.current_string_label.setAlignment(Qt.AlignCenter)
        string_font = QFont("Consolas", 36, QFont.Bold)
        self.current_string_label.setFont(string_font)
        self.current_string_label.setStyleSheet("""
            QLabel {
                background-color: #f0f0f0;
                border: 2px solid #cccccc;
                border-radius: 10px;
                padding: 20px;
                color: #333333;
            }
        """)
        string_layout.addWidget(self.current_string_label)
        
        # ASCII数组显示
        self.ascii_array_label = QLabel("ASCII数组: --")
        self.ascii_array_label.setAlignment(Qt.AlignCenter)
        ascii_font = QFont("Consolas", 12)
        self.ascii_array_label.setFont(ascii_font)
        string_layout.addWidget(self.ascii_array_label)
        
        string_group.setLayout(string_layout)
        layout.addWidget(string_group)
        
        # 串口状态显示
        status_group = QGroupBox("串口状态")
        status_layout = QGridLayout()
        
        self.input_status_label = QLabel("输入串口: ● 已断开")
        self.input_status_label.setFont(QFont("Microsoft YaHei", 12))
        self.input_status_label.setStyleSheet("color: gray;")
        status_layout.addWidget(self.input_status_label, 0, 0)
        
        self.output_status_label = QLabel("输出串口: ● 已断开")
        self.output_status_label.setFont(QFont("Microsoft YaHei", 12))
        self.output_status_label.setStyleSheet("color: gray;")
        status_layout.addWidget(self.output_status_label, 0, 1)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # 控制按钮
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("启动网关")
        self.start_btn.setFont(QFont("Microsoft YaHei", 14))
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.start_btn.clicked.connect(self.parent.start_gateway if self.parent else lambda: None)
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("停止网关")
        self.stop_btn.setFont(QFont("Microsoft YaHei", 14))
        self.stop_btn.setMinimumHeight(50)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.stop_btn.clicked.connect(self.parent.stop_gateway if self.parent else lambda: None)
        button_layout.addWidget(self.stop_btn)
        
        layout.addLayout(button_layout)
        
        # 系统状态
        self.system_status_label = QLabel("系统状态: 已停止")
        self.system_status_label.setAlignment(Qt.AlignCenter)
        self.system_status_label.setFont(QFont("Microsoft YaHei", 12))
        layout.addWidget(self.system_status_label)
        
        self.last_update_label = QLabel("最后更新: --")
        self.last_update_label.setAlignment(Qt.AlignCenter)
        self.last_update_label.setFont(QFont("Microsoft YaHei", 10))
        layout.addWidget(self.last_update_label)
        
        layout.addStretch()
        self.setLayout(layout)
        
    def update_string(self, text):
        """更新当前字符串显示"""
        self.current_string_label.setText(text)
        
        # 更新ASCII数组显示
        ascii_values = [str(ord(c)) for c in text]
        self.ascii_array_label.setText(f"ASCII数组: [{', '.join(ascii_values)}]")
        
    def update_input_status(self, status, is_error=False):
        """更新输入串口状态"""
        self.input_status_label.setText(f"输入串口: ● {status}")
        if is_error:
            self.input_status_label.setStyleSheet("color: red;")
        elif "已连接" in status:
            self.input_status_label.setStyleSheet("color: green;")
        else:
            self.input_status_label.setStyleSheet("color: gray;")
            
    def update_output_status(self, status, is_error=False):
        """更新输出串口状态"""
        self.output_status_label.setText(f"输出串口: ● {status}")
        if is_error:
            self.output_status_label.setStyleSheet("color: red;")
        elif "已连接" in status:
            self.output_status_label.setStyleSheet("color: green;")
        else:
            self.output_status_label.setStyleSheet("color: gray;")
            
    def update_system_status(self, status):
        """更新系统状态"""
        self.system_status_label.setText(f"系统状态: {status}")
        
    def update_last_update(self, timestamp):
        """更新最后更新时间"""
        self.last_update_label.setText(f"最后更新: {timestamp}")
        
    def set_running_state(self, running):
        """设置运行状态"""
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)


class SettingsPage(QWidget):
    """设置页 - 串口配置和测试功能"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        self.load_config()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 串口配置区域
        config_layout = QHBoxLayout()
        
        # 输入串口配置
        input_group = QGroupBox("输入串口配置 (连接扫码枪)")
        input_layout = QGridLayout()
        
        input_layout.addWidget(QLabel("串口:"), 0, 0)
        self.input_port_combo = QComboBox()
        self.input_port_combo.addItems([f"COM{i}" for i in range(1, 21)])
        input_layout.addWidget(self.input_port_combo, 0, 1)
        
        input_layout.addWidget(QLabel("波特率:"), 1, 0)
        self.input_baud_combo = QComboBox()
        self.input_baud_combo.addItems(["9600", "19200", "38400", "57600", "115200"])
        input_layout.addWidget(self.input_baud_combo, 1, 1)
        
        input_layout.addWidget(QLabel("数据位:"), 2, 0)
        self.input_data_combo = QComboBox()
        self.input_data_combo.addItems(["8", "7", "6", "5"])
        input_layout.addWidget(self.input_data_combo, 2, 1)
        
        input_layout.addWidget(QLabel("校验:"), 3, 0)
        self.input_parity_combo = QComboBox()
        self.input_parity_combo.addItems(["N-无校验", "E-偶校验", "O-奇校验"])
        input_layout.addWidget(self.input_parity_combo, 3, 1)
        
        input_layout.addWidget(QLabel("停止位:"), 4, 0)
        self.input_stop_combo = QComboBox()
        self.input_stop_combo.addItems(["1", "1.5", "2"])
        input_layout.addWidget(self.input_stop_combo, 4, 1)
        
        input_layout.addWidget(QLabel("接收模式:"), 5, 0)
        self.receive_mode_combo = QComboBox()
        self.receive_mode_combo.addItems(["分隔符", "固定长度"])
        self.receive_mode_combo.currentIndexChanged.connect(self.on_receive_mode_changed)
        input_layout.addWidget(self.receive_mode_combo, 5, 1)
        
        input_layout.addWidget(QLabel("分隔符:"), 6, 0)
        self.delimiter_combo = QComboBox()
        self.delimiter_combo.addItems(["\\r\\n (CRLF)", "\\n (LF)", "\\r (CR)", "\\t (TAB)", "自定义"])
        self.delimiter_combo.setEditable(True)
        input_layout.addWidget(self.delimiter_combo, 6, 1)
        
        input_layout.addWidget(QLabel("固定长度:"), 7, 0)
        self.fixed_length_spin = QSpinBox()
        self.fixed_length_spin.setRange(1, 40)
        self.fixed_length_spin.setValue(20)
        self.fixed_length_spin.setEnabled(False)
        input_layout.addWidget(self.fixed_length_spin, 7, 1)
        
        input_group.setLayout(input_layout)
        config_layout.addWidget(input_group)
        
        # 输出串口配置
        output_group = QGroupBox("输出串口配置 (Modbus从站)")
        output_layout = QGridLayout()
        
        output_layout.addWidget(QLabel("串口:"), 0, 0)
        self.output_port_combo = QComboBox()
        self.output_port_combo.addItems([f"COM{i}" for i in range(1, 21)])
        output_layout.addWidget(self.output_port_combo, 0, 1)
        
        output_layout.addWidget(QLabel("波特率:"), 1, 0)
        self.output_baud_combo = QComboBox()
        self.output_baud_combo.addItems(["9600", "19200", "38400", "57600", "115200"])
        output_layout.addWidget(self.output_baud_combo, 1, 1)
        
        output_layout.addWidget(QLabel("数据位:"), 2, 0)
        self.output_data_combo = QComboBox()
        self.output_data_combo.addItems(["8", "7", "6", "5"])
        output_layout.addWidget(self.output_data_combo, 2, 1)
        
        output_layout.addWidget(QLabel("校验:"), 3, 0)
        self.output_parity_combo = QComboBox()
        self.output_parity_combo.addItems(["N-无校验", "E-偶校验", "O-奇校验"])
        output_layout.addWidget(self.output_parity_combo, 3, 1)
        
        output_layout.addWidget(QLabel("停止位:"), 4, 0)
        self.output_stop_combo = QComboBox()
        self.output_stop_combo.addItems(["1", "1.5", "2"])
        output_layout.addWidget(self.output_stop_combo, 4, 1)
        
        output_layout.addWidget(QLabel("从站地址:"), 5, 0)
        self.slave_addr_spin = QSpinBox()
        self.slave_addr_spin.setRange(1, 247)
        self.slave_addr_spin.setValue(1)
        output_layout.addWidget(self.slave_addr_spin, 5, 1)
        
        output_layout.addWidget(QLabel("寄存器:"), 6, 0)
        reg_label = QLabel("40001~40020 (20个保持寄存器)")
        reg_label.setStyleSheet("color: gray;")
        output_layout.addWidget(reg_label, 6, 1)
        
        output_group.setLayout(output_layout)
        config_layout.addWidget(output_group)
        
        layout.addLayout(config_layout)
        
        # 数据更新周期设置
        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("数据更新周期:"))
        self.update_interval_spin = QSpinBox()
        self.update_interval_spin.setRange(100, 10000)
        self.update_interval_spin.setValue(1000)
        self.update_interval_spin.setSuffix(" ms")
        interval_layout.addWidget(self.update_interval_spin)
        interval_layout.addStretch()
        layout.addLayout(interval_layout)
        
        # 测试功能
        test_group = QGroupBox("测试功能")
        test_layout = QHBoxLayout()
        
        test_layout.addWidget(QLabel("测试字符串:"))
        self.test_string_edit = QLineEdit()
        self.test_string_edit.setText("ABCDEFGHIJ1234567890")
        self.test_string_edit.setMaxLength(40)
        test_layout.addWidget(self.test_string_edit)
        
        self.send_test_btn = QPushButton("发送测试数据到输入串口")
        self.send_test_btn.clicked.connect(self.send_test_data)
        test_layout.addWidget(self.send_test_btn)
        
        test_group.setLayout(test_layout)
        layout.addWidget(test_group)
        
        # 保存配置按钮
        self.save_btn = QPushButton("保存配置")
        self.save_btn.clicked.connect(self.save_config)
        layout.addWidget(self.save_btn)
        
        layout.addStretch()
        self.setLayout(layout)
        
    def on_receive_mode_changed(self, index):
        """接收模式改变时更新UI"""
        is_delimiter = (index == 0)
        self.delimiter_combo.setEnabled(is_delimiter)
        self.fixed_length_spin.setEnabled(not is_delimiter)
        
    def send_test_data(self):
        """发送测试数据"""
        if self.parent:
            test_data = self.test_string_edit.text()
            if test_data:
                self.parent.send_test_data(test_data)
            else:
                QMessageBox.warning(self, "警告", "测试字符串不能为空")
        
    def get_config(self):
        """获取当前配置"""
        # 解析校验位
        parity_map = {"N-无校验": "N", "E-偶校验": "E", "O-奇校验": "O"}
        input_parity = parity_map.get(self.input_parity_combo.currentText(), "N")
        output_parity = parity_map.get(self.output_parity_combo.currentText(), "N")
        
        # 解析停止位
        stop_map = {"1": 1, "1.5": 1.5, "2": 2}
        input_stop = stop_map.get(self.input_stop_combo.currentText(), 1)
        output_stop = stop_map.get(self.output_stop_combo.currentText(), 1)
        
        # 解析分隔符
        delimiter_text = self.delimiter_combo.currentText()
        if "CRLF" in delimiter_text:
            delimiter = "\\r\\n"
        elif "(LF)" in delimiter_text:
            delimiter = "\\n"
        elif "(CR)" in delimiter_text:
            delimiter = "\\r"
        elif "(TAB)" in delimiter_text:
            delimiter = "\\t"
        else:
            delimiter = delimiter_text
            
        return {
            "input_serial": {
                "port": self.input_port_combo.currentText(),
                "baudrate": int(self.input_baud_combo.currentText()),
                "bytesize": int(self.input_data_combo.currentText()),
                "parity": input_parity,
                "stopbits": input_stop,
                "receive_mode": "delimiter" if self.receive_mode_combo.currentIndex() == 0 else "fixed_length",
                "delimiter": delimiter,
                "fixed_length": self.fixed_length_spin.value()
            },
            "output_serial": {
                "port": self.output_port_combo.currentText(),
                "baudrate": int(self.output_baud_combo.currentText()),
                "bytesize": int(self.output_data_combo.currentText()),
                "parity": output_parity,
                "stopbits": output_stop,
                "slave_address": self.slave_addr_spin.value()
            },
            "update_interval": self.update_interval_spin.value(),
            "test_string": self.test_string_edit.text()
        }
        
    def save_config(self):
        """保存配置到文件"""
        config = self.get_config()
        try:
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            QMessageBox.information(self, "成功", "配置已保存")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存配置失败: {str(e)}")
            
    def load_config(self):
        """从文件加载配置"""
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
                
            # 应用输入串口配置
            input_cfg = config.get("input_serial", {})
            self.input_port_combo.setCurrentText(input_cfg.get("port", "COM1"))
            self.input_baud_combo.setCurrentText(str(input_cfg.get("baudrate", 9600)))
            self.input_data_combo.setCurrentText(str(input_cfg.get("bytesize", 8)))
            
            parity = input_cfg.get("parity", "N")
            parity_text = {"N": "N-无校验", "E": "E-偶校验", "O": "O-奇校验"}.get(parity, "N-无校验")
            self.input_parity_combo.setCurrentText(parity_text)
            
            stop = input_cfg.get("stopbits", 1)
            stop_text = {1: "1", 1.5: "1.5", 2: "2"}.get(stop, "1")
            self.input_stop_combo.setCurrentText(stop_text)
            
            receive_mode = input_cfg.get("receive_mode", "delimiter")
            self.receive_mode_combo.setCurrentIndex(0 if receive_mode == "delimiter" else 1)
            
            delimiter = input_cfg.get("delimiter", "\\r\\n")
            if delimiter == "\\r\\n":
                self.delimiter_combo.setCurrentText("\\r\\n (CRLF)")
            elif delimiter == "\\n":
                self.delimiter_combo.setCurrentText("\\n (LF)")
            elif delimiter == "\\r":
                self.delimiter_combo.setCurrentText("\\r (CR)")
            elif delimiter == "\\t":
                self.delimiter_combo.setCurrentText("\\t (TAB)")
            else:
                self.delimiter_combo.setCurrentText(delimiter)
                
            self.fixed_length_spin.setValue(input_cfg.get("fixed_length", 20))
            
            # 应用输出串口配置
            output_cfg = config.get("output_serial", {})
            self.output_port_combo.setCurrentText(output_cfg.get("port", "COM2"))
            self.output_baud_combo.setCurrentText(str(output_cfg.get("baudrate", 9600)))
            self.output_data_combo.setCurrentText(str(output_cfg.get("bytesize", 8)))
            
            parity = output_cfg.get("parity", "N")
            parity_text = {"N": "N-无校验", "E": "E-偶校验", "O": "O-奇校验"}.get(parity, "N-无校验")
            self.output_parity_combo.setCurrentText(parity_text)
            
            stop = output_cfg.get("stopbits", 1)
            stop_text = {1: "1", 1.5: "1.5", 2: "2"}.get(stop, "1")
            self.output_stop_combo.setCurrentText(stop_text)
            
            self.slave_addr_spin.setValue(output_cfg.get("slave_address", 1))
            
            # 应用其他配置
            self.update_interval_spin.setValue(config.get("update_interval", 1000))
            self.test_string_edit.setText(config.get("test_string", "ABCDEFGHIJ1234567890"))
            
        except Exception as e:
            print(f"加载配置失败: {e}")


class BufferPage(QWidget):
    """缓冲监视页 - 显示输入输出缓冲区"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 输入缓冲区
        input_group = QGroupBox("输入缓冲区 - 现场设备原始数据")
        input_layout = QVBoxLayout()
        
        self.input_buffer = QPlainTextEdit()
        self.input_buffer.setReadOnly(True)
        self.input_buffer.setMaximumBlockCount(1000)
        self.input_buffer.setFont(QFont("Consolas", 10))
        input_layout.addWidget(self.input_buffer)
        
        self.clear_input_btn = QPushButton("清空输入")
        self.clear_input_btn.clicked.connect(self.input_buffer.clear)
        input_layout.addWidget(self.clear_input_btn)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # 识别结果
        result_group = QGroupBox("识别结果")
        result_layout = QGridLayout()
        
        result_layout.addWidget(QLabel("当前字符串:"), 0, 0)
        self.current_string_edit = QLineEdit()
        self.current_string_edit.setReadOnly(True)
        self.current_string_edit.setFont(QFont("Consolas", 12))
        result_layout.addWidget(self.current_string_edit, 0, 1)
        
        result_layout.addWidget(QLabel("ASCII数组:"), 1, 0)
        self.ascii_array_edit = QLineEdit()
        self.ascii_array_edit.setReadOnly(True)
        self.ascii_array_edit.setFont(QFont("Consolas", 10))
        result_layout.addWidget(self.ascii_array_edit, 1, 1)
        
        result_layout.addWidget(QLabel("数据长度:"), 2, 0)
        self.data_length_edit = QLineEdit()
        self.data_length_edit.setReadOnly(True)
        result_layout.addWidget(self.data_length_edit, 2, 1)
        
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        # 输出缓冲区
        output_group = QGroupBox("输出缓冲区 - Modbus命令")
        output_layout = QVBoxLayout()
        
        self.output_buffer = QPlainTextEdit()
        self.output_buffer.setReadOnly(True)
        self.output_buffer.setMaximumBlockCount(1000)
        self.output_buffer.setFont(QFont("Consolas", 10))
        output_layout.addWidget(self.output_buffer)
        
        self.clear_output_btn = QPushButton("清空输出")
        self.clear_output_btn.clicked.connect(self.output_buffer.clear)
        output_layout.addWidget(self.clear_output_btn)
        
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        self.setLayout(layout)
        
    def add_input_data(self, timestamp, hex_data, decoded_str):
        """添加输入数据到缓冲区"""
        self.input_buffer.appendPlainText(f"{timestamp} | {hex_data} | {decoded_str}")
        
    def add_output_data(self, timestamp, direction, hex_data):
        """添加输出数据到缓冲区"""
        arrow = "←" if direction == "rx" else "→"
        self.output_buffer.appendPlainText(f"{timestamp} | {arrow} | {hex_data}")
        
    def update_result(self, text):
        """更新识别结果"""
        self.current_string_edit.setText(text)
        ascii_values = [str(ord(c)) for c in text]
        self.ascii_array_edit.setText(f"[{', '.join(ascii_values)}]")
        self.data_length_edit.setText(f"{len(text)} 字节")


class RegisterPage(QWidget):
    """寄存器页 - 显示Modbus寄存器值"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题和最后更新时间
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("保持寄存器 40001~40020"))
        header_layout.addStretch()
        self.last_update_label = QLabel("最后更新: --")
        header_layout.addWidget(self.last_update_label)
        layout.addLayout(header_layout)
        
        # 寄存器表格
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["地址", "十六进制", "十进制", "字符"])
        self.table.setRowCount(20)
        self.table.setFont(QFont("Consolas", 10))
        
        # 设置列宽
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        
        # 初始化表格
        for i in range(20):
            addr_item = QTableWidgetItem(f"400{i+1:02d}")
            addr_item.setTextAlignment(Qt.AlignCenter)
            addr_item.setFlags(addr_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 0, addr_item)
            
            for col in range(1, 4):
                item = QTableWidgetItem("--")
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, col, item)
        
        layout.addWidget(self.table)
        self.setLayout(layout)
        
    def update_registers(self, registers):
        """更新寄存器显示"""
        for i, value in enumerate(registers):
            if i >= 20:
                break
                
            # 十六进制
            hex_item = QTableWidgetItem(f"0x{value:04X}")
            hex_item.setTextAlignment(Qt.AlignCenter)
            hex_item.setFlags(hex_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 1, hex_item)
            
            # 十进制
            dec_item = QTableWidgetItem(str(value))
            dec_item.setTextAlignment(Qt.AlignCenter)
            dec_item.setFlags(dec_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 2, dec_item)
            
            # 字符 (高字节和低字节)
            high_byte = (value >> 8) & 0xFF
            low_byte = value & 0xFF
            char_str = ""
            if 32 <= high_byte <= 126:
                char_str += chr(high_byte)
            else:
                char_str += "."
            if 32 <= low_byte <= 126:
                char_str += chr(low_byte)
            else:
                char_str += "."
            char_item = QTableWidgetItem(char_str)
            char_item.setTextAlignment(Qt.AlignCenter)
            char_item.setFlags(char_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 3, char_item)
            
        # 更新最后更新时间
        self.last_update_label.setText(f"最后更新: {datetime.now().strftime('%H:%M:%S')}")
