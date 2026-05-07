"""简化版GUI - 移除复杂样式"""
import json
import csv
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QComboBox, QLineEdit, QSpinBox, QTabWidget, QPlainTextEdit,
                             QGroupBox, QGridLayout, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt


class MainPage(QWidget):
    """主画面"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 试用倒计时（顶部）
        self.trial_time_label = QLabel("")
        self.trial_time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.trial_time_label)
        
        # 标题
        title = QLabel("字符串转Modbus网关")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 当前字符串
        self.current_string_label = QLabel("当前字符串: --")
        layout.addWidget(self.current_string_label)
        
        # ASCII数组
        self.ascii_array_label = QLabel("ASCII数组: --")
        layout.addWidget(self.ascii_array_label)
        
        # 指示灯区域
        indicator_group = QGroupBox("物料指示灯")
        indicator_layout = QHBoxLayout()
        indicator_layout.setSpacing(10)
        
        self.indicators = []
        for i in range(8):
            indicator_widget = QWidget()
            indicator_layout_inner = QVBoxLayout(indicator_widget)
            indicator = QLabel()
            indicator.setFixedSize(24, 24)
            indicator.setStyleSheet("background-color: gray; border-radius: 12px;")
            self.indicators.append(indicator)
            label = QLabel(f"{i+1}#")
            label.setAlignment(Qt.AlignCenter)
            indicator_layout_inner.addWidget(indicator, alignment=Qt.AlignCenter)
            indicator_layout_inner.addWidget(label)
            indicator_layout.addWidget(indicator_widget)
        
        indicator_group.setLayout(indicator_layout)
        layout.addWidget(indicator_group)
        
        # 状态
        self.input_status_label = QLabel("输入串口: 已断开")
        layout.addWidget(self.input_status_label)
        
        self.output_status_label = QLabel("输出串口: 已断开")
        layout.addWidget(self.output_status_label)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.start_btn = QPushButton("启动网关")
        self.start_btn.clicked.connect(self.parent.start_gateway if self.parent else lambda: None)
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("停止网关")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.parent.stop_gateway if self.parent else lambda: None)
        button_layout.addWidget(self.stop_btn)
        
        layout.addLayout(button_layout)
        
        # 测试功能
        test_group = QGroupBox("测试功能")
        test_layout = QHBoxLayout()
        self.test_string_edit = QLineEdit("E280110570000214EAB502A5")
        self.test_string_edit.setPlaceholderText("输入测试字符串")
        test_layout.addWidget(self.test_string_edit)
        
        self.send_test_btn = QPushButton("发送测试数据")
        self.send_test_btn.clicked.connect(self.send_test_data)
        test_layout.addWidget(self.send_test_btn)
        
        test_group.setLayout(test_layout)
        layout.addWidget(test_group)
        
        # 系统状态
        self.system_status_label = QLabel("系统状态: 已停止")
        layout.addWidget(self.system_status_label)
        
        self.last_update_label = QLabel("最后更新: --")
        layout.addWidget(self.last_update_label)
        
        # 试用时间（仅试用模式显示）
        self.setLayout(layout)
        
    def send_test_data(self):
        if self.parent:
            test_data = self.test_string_edit.text()
            if test_data:
                self.parent.send_test_data(test_data)
            else:
                QMessageBox.warning(self, "警告", "测试字符串不能为空")
        
    def update_string(self, text):
        self.current_string = text
        self.current_string_label.setText(f"当前字符串: {text}")
        ascii_values = [str(ord(c)) for c in text]
        self.ascii_array_label.setText(f"ASCII数组: [{', '.join(ascii_values)}]")
    
    def get_current_string(self):
        """获取当前字符串"""
        return getattr(self, 'current_string', "")
        
    def update_input_status(self, status, is_error=False):
        self.input_status = status
        self.input_status_label.setText(f"输入串口: {status}")
    
    def get_input_status(self):
        """获取输入串口状态"""
        return getattr(self, 'input_status', "未连接")
        
    def update_output_status(self, status, is_error=False):
        self.output_status = status
        self.output_status_label.setText(f"输出串口: {status}")
    
    def get_output_status(self):
        """获取输出串口状态"""
        return getattr(self, 'output_status', "未连接")
        
    def update_system_status(self, status):
        self.system_status_label.setText(f"系统状态: {status}")
        
    def update_last_update(self, timestamp):
        self.last_update_label.setText(f"最后更新: {timestamp}")
        
    def set_running_state(self, running):
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        
    def update_indicators(self, register_value):
        """更新指示灯状态"""
        for i, indicator in enumerate(self.indicators):
            if register_value == i + 1:
                indicator.setStyleSheet("background-color: green; border-radius: 12px;")
            else:
                indicator.setStyleSheet("background-color: gray; border-radius: 12px;")
    
    def update_trial_time(self, time_str):
        """更新试用时间显示"""
        self.trial_time_label.setText(f"<font color='red'>{time_str}</font>")


class SettingsPage(QWidget):
    """设置页"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        self.load_config()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 试用倒计时（顶部）
        self.trial_time_label = QLabel("")
        self.trial_time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.trial_time_label)
        
        # 输入串口配置
        input_group = QGroupBox("输入串口配置")
        input_layout = QGridLayout()
        
        input_layout.addWidget(QLabel("串口:"), 0, 0)
        self.input_port_combo = QComboBox()
        self.input_port_combo.addItems([f"COM{i}" for i in range(1, 21)])
        input_layout.addWidget(self.input_port_combo, 0, 1)
        
        input_layout.addWidget(QLabel("波特率:"), 1, 0)
        self.input_baud_combo = QComboBox()
        self.input_baud_combo.addItems(["9600", "19200", "38400", "57600", "115200"])
        input_layout.addWidget(self.input_baud_combo, 1, 1)
        
        input_layout.addWidget(QLabel("校验:"), 2, 0)
        self.input_parity_combo = QComboBox()
        self.input_parity_combo.addItems(["N", "E", "O"])
        input_layout.addWidget(self.input_parity_combo, 2, 1)
        
        input_layout.addWidget(QLabel("停止位:"), 3, 0)
        self.input_stop_combo = QComboBox()
        self.input_stop_combo.addItems(["1", "2"])
        input_layout.addWidget(self.input_stop_combo, 3, 1)
        
        input_layout.addWidget(QLabel("接收模式:"), 4, 0)
        self.receive_mode_combo = QComboBox()
        self.receive_mode_combo.addItems(["delimiter", "fixed_length"])
        self.receive_mode_combo.currentIndexChanged.connect(self.on_receive_mode_changed)
        input_layout.addWidget(self.receive_mode_combo, 4, 1)
        
        input_layout.addWidget(QLabel("分隔符:"), 5, 0)
        self.delimiter_edit = QLineEdit("\\r\\n")
        input_layout.addWidget(self.delimiter_edit, 5, 1)
        
        input_layout.addWidget(QLabel("固定长度:"), 6, 0)
        self.fixed_length_spin = QSpinBox()
        self.fixed_length_spin.setRange(1, 40)
        self.fixed_length_spin.setValue(20)
        self.fixed_length_spin.setEnabled(False)
        input_layout.addWidget(self.fixed_length_spin, 6, 1)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # 输出串口配置
        output_group = QGroupBox("输出串口配置")
        output_layout = QGridLayout()
        
        output_layout.addWidget(QLabel("串口:"), 0, 0)
        self.output_port_combo = QComboBox()
        self.output_port_combo.addItems([f"COM{i}" for i in range(1, 21)])
        output_layout.addWidget(self.output_port_combo, 0, 1)
        
        output_layout.addWidget(QLabel("波特率:"), 1, 0)
        self.output_baud_combo = QComboBox()
        self.output_baud_combo.addItems(["9600", "19200", "38400", "57600", "115200"])
        output_layout.addWidget(self.output_baud_combo, 1, 1)
        
        output_layout.addWidget(QLabel("校验:"), 2, 0)
        self.output_parity_combo = QComboBox()
        self.output_parity_combo.addItems(["N", "E", "O"])
        output_layout.addWidget(self.output_parity_combo, 2, 1)
        
        output_layout.addWidget(QLabel("停止位:"), 3, 0)
        self.output_stop_combo = QComboBox()
        self.output_stop_combo.addItems(["1", "2"])
        output_layout.addWidget(self.output_stop_combo, 3, 1)
        
        output_layout.addWidget(QLabel("从站地址:"), 4, 0)
        self.slave_addr_spin = QSpinBox()
        self.slave_addr_spin.setRange(1, 247)
        self.slave_addr_spin.setValue(1)
        output_layout.addWidget(self.slave_addr_spin, 4, 1)
        
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # 更新周期
        layout.addWidget(QLabel("数据更新周期(ms):"))
        self.update_interval_spin = QSpinBox()
        self.update_interval_spin.setRange(100, 10000)
        self.update_interval_spin.setValue(1000)
        layout.addWidget(self.update_interval_spin)
        
        # 测试功能
        layout.addWidget(QLabel("测试字符串:"))
        self.test_string_edit = QLineEdit("E280110570000214EAB502A5")
        layout.addWidget(self.test_string_edit)
        
        self.send_test_btn = QPushButton("发送测试数据")
        self.send_test_btn.clicked.connect(self.send_test_data)
        layout.addWidget(self.send_test_btn)
        
        self.save_btn = QPushButton("保存配置")
        self.save_btn.clicked.connect(self.save_config)
        layout.addWidget(self.save_btn)
        
        self.user_settings_btn = QPushButton("用户设置")
        self.user_settings_btn.clicked.connect(self.open_user_settings)
        layout.addWidget(self.user_settings_btn)
        
        self.setLayout(layout)
    
    def open_user_settings(self):
        """打开用户设置对话框"""
        if self.parent and hasattr(self.parent, 'show_user_settings'):
            self.parent.show_user_settings()
        
    def on_receive_mode_changed(self, index):
        is_delimiter = (index == 0)
        self.delimiter_edit.setEnabled(is_delimiter)
        self.fixed_length_spin.setEnabled(not is_delimiter)
        
    def send_test_data(self):
        if self.parent:
            test_data = self.test_string_edit.text()
            if test_data:
                self.parent.send_test_data(test_data)
            else:
                QMessageBox.warning(self, "警告", "测试字符串不能为空")
        
    def get_config(self):
        return {
            "input_serial": {
                "port": self.input_port_combo.currentText(),
                "baudrate": int(self.input_baud_combo.currentText()),
                "bytesize": 8,
                "parity": self.input_parity_combo.currentText(),
                "stopbits": int(self.input_stop_combo.currentText()),
                "receive_mode": self.receive_mode_combo.currentText(),
                "delimiter": self.delimiter_edit.text(),
                "fixed_length": self.fixed_length_spin.value()
            },
            "output_serial": {
                "port": self.output_port_combo.currentText(),
                "baudrate": int(self.output_baud_combo.currentText()),
                "bytesize": 8,
                "parity": self.output_parity_combo.currentText(),
                "stopbits": int(self.output_stop_combo.currentText()),
                "slave_address": self.slave_addr_spin.value()
            },
            "update_interval": self.update_interval_spin.value(),
            "test_string": self.test_string_edit.text()
        }
        
    def save_config(self):
        config = self.get_config()
        try:
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4)
            QMessageBox.information(self, "成功", "配置已保存")
        except Exception as e:
            QMessageBox.critical(self, "错误", str(e))
            
    def load_config(self):
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
                
            input_cfg = config.get("input_serial", {})
            self.input_port_combo.setCurrentText(input_cfg.get("port", "COM1"))
            self.input_baud_combo.setCurrentText(str(input_cfg.get("baudrate", 9600)))
            self.input_parity_combo.setCurrentText(input_cfg.get("parity", "N"))
            self.input_stop_combo.setCurrentText(str(input_cfg.get("stopbits", 1)))
            self.receive_mode_combo.setCurrentText(input_cfg.get("receive_mode", "delimiter"))
            self.delimiter_edit.setText(input_cfg.get("delimiter", "\\r\\n"))
            self.fixed_length_spin.setValue(input_cfg.get("fixed_length", 20))
            
            output_cfg = config.get("output_serial", {})
            self.output_port_combo.setCurrentText(output_cfg.get("port", "COM2"))
            self.output_baud_combo.setCurrentText(str(output_cfg.get("baudrate", 9600)))
            self.output_parity_combo.setCurrentText(output_cfg.get("parity", "N"))
            self.output_stop_combo.setCurrentText(str(output_cfg.get("stopbits", 1)))
            self.slave_addr_spin.setValue(output_cfg.get("slave_address", 1))
            
            self.update_interval_spin.setValue(config.get("update_interval", 1000))
            self.test_string_edit.setText(config.get("test_string", "ABCDEFGHIJ"))
        except Exception as e:
            pass
    
    def update_trial_time(self, time_str):
        """更新试用时间显示"""
        self.trial_time_label.setText(f"<font color='red'>{time_str}</font>")


class BufferPage(QWidget):
    """缓冲监视页"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 试用倒计时（顶部）
        self.trial_time_label = QLabel("")
        self.trial_time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.trial_time_label)
        
        # 输入缓冲区
        input_group = QGroupBox("输入缓冲区")
        input_layout = QVBoxLayout()
        self.input_buffer = QPlainTextEdit()
        self.input_buffer.setReadOnly(True)
        self.input_buffer.setMaximumBlockCount(1000)
        input_layout.addWidget(self.input_buffer)
        
        input_btn_layout = QHBoxLayout()
        self.clear_input_btn = QPushButton("清空输入")
        self.clear_input_btn.clicked.connect(self.input_buffer.clear)
        input_btn_layout.addWidget(self.clear_input_btn)
        
        self.export_input_btn = QPushButton("导出CSV")
        self.export_input_btn.clicked.connect(self.export_input_buffer)
        input_btn_layout.addWidget(self.export_input_btn)
        
        input_layout.addLayout(input_btn_layout)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # 识别结果
        result_group = QGroupBox("识别结果")
        result_layout = QVBoxLayout()
        self.current_string_edit = QLineEdit()
        self.current_string_edit.setReadOnly(True)
        result_layout.addWidget(self.current_string_edit)
        self.ascii_array_edit = QLineEdit()
        self.ascii_array_edit.setReadOnly(True)
        result_layout.addWidget(self.ascii_array_edit)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        # 测试功能
        test_group = QGroupBox("测试功能")
        test_layout = QHBoxLayout()
        self.test_string_edit = QLineEdit("E280110570000214EAB502A5")
        self.test_string_edit.setPlaceholderText("输入测试字符串")
        test_layout.addWidget(self.test_string_edit)
        
        self.send_test_btn = QPushButton("发送测试数据")
        self.send_test_btn.clicked.connect(self.send_test_data)
        test_layout.addWidget(self.send_test_btn)
        
        test_group.setLayout(test_layout)
        layout.addWidget(test_group)
        
        # 输出缓冲区
        output_group = QGroupBox("输出缓冲区")
        output_layout = QVBoxLayout()
        self.output_buffer = QPlainTextEdit()
        self.output_buffer.setReadOnly(True)
        self.output_buffer.setMaximumBlockCount(1000)
        output_layout.addWidget(self.output_buffer)
        
        output_btn_layout = QHBoxLayout()
        self.clear_output_btn = QPushButton("清空输出")
        self.clear_output_btn.clicked.connect(self.output_buffer.clear)
        output_btn_layout.addWidget(self.clear_output_btn)
        
        self.export_output_btn = QPushButton("导出CSV")
        self.export_output_btn.clicked.connect(self.export_output_buffer)
        output_btn_layout.addWidget(self.export_output_btn)
        
        output_layout.addLayout(output_btn_layout)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        self.setLayout(layout)
        
    def send_test_data(self):
        if self.parent:
            test_data = self.test_string_edit.text()
            if test_data:
                self.parent.send_test_data(test_data)
            else:
                QMessageBox.warning(self, "警告", "测试字符串不能为空")
        
    def add_input_data(self, timestamp, hex_data, decoded_str):
        self.input_buffer.appendPlainText(f"{timestamp} | {hex_data} | {decoded_str}")
        
    def add_output_data(self, timestamp, direction, hex_data):
        arrow = "←" if direction == "rx" else "→"
        self.output_buffer.appendPlainText(f"{timestamp} | {arrow} | {hex_data}")
        
    def update_result(self, text):
        self.current_string_edit.setText(text)
        ascii_values = [str(ord(c)) for c in text]
        self.ascii_array_edit.setText(f"[{', '.join(ascii_values)}]")
        
    def export_input_buffer(self):
        """导出输入缓冲区到CSV文件"""
        filename, _ = QFileDialog.getSaveFileName(self, "导出输入缓冲区", 
                                                  f"input_buffer_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", 
                                                  "CSV文件 (*.csv)")
        if filename:
            try:
                content = self.input_buffer.toPlainText()
                lines = content.split('\n')
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["时间戳", "HEX数据", "解码字符串"])
                    for line in lines:
                        if '|' in line:
                            parts = line.split('|', 2)
                            if len(parts) >= 3:
                                writer.writerow([parts[0].strip(), parts[1].strip(), parts[2].strip()])
                QMessageBox.information(self, "成功", "输入缓冲区已导出")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
        
    def export_output_buffer(self):
        """导出输出缓冲区到CSV文件"""
        filename, _ = QFileDialog.getSaveFileName(self, "导出输出缓冲区", 
                                                  f"output_buffer_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", 
                                                  "CSV文件 (*.csv)")
        if filename:
            try:
                content = self.output_buffer.toPlainText()
                lines = content.split('\n')
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["时间戳", "方向", "HEX数据"])
                    for line in lines:
                        if '|' in line:
                            parts = line.split('|', 2)
                            if len(parts) >= 3:
                                writer.writerow([parts[0].strip(), parts[1].strip(), parts[2].strip()])
                QMessageBox.information(self, "成功", "输出缓冲区已导出")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def update_trial_time(self, time_str):
        """更新试用时间显示"""
        self.trial_time_label.setText(f"<font color='red'>{time_str}</font>")


class RegisterPage(QWidget):
    """寄存器页"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 试用倒计时（顶部）
        self.trial_time_label = QLabel("")
        self.trial_time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.trial_time_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["地址", "十六进制", "十进制", "字符"])
        self.table.setRowCount(20)
        
        for i in range(20):
            self.table.setItem(i, 0, QTableWidgetItem(f"400{i+1:02d}"))
            for col in range(1, 4):
                self.table.setItem(i, col, QTableWidgetItem("--"))
        
        layout.addWidget(self.table)
        self.setLayout(layout)
        
    def update_registers(self, registers):
        for i, value in enumerate(registers):
            if i >= 20:
                break
            self.table.setItem(i, 1, QTableWidgetItem(f"0x{value:04X}"))
            self.table.setItem(i, 2, QTableWidgetItem(str(value)))
            high_byte = (value >> 8) & 0xFF
            low_byte = value & 0xFF
            char1 = chr(high_byte) if 32 <= high_byte <= 126 else '.'
            char2 = chr(low_byte) if 32 <= low_byte <= 126 else '.'
            self.table.setItem(i, 3, QTableWidgetItem(f"{char1}{char2}"))
    
    def update_trial_time(self, time_str):
        """更新试用时间显示"""
        self.trial_time_label.setText(f"<font color='red'>{time_str}</font>")


class StatusPage(QWidget):
    """状态画面"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 试用倒计时（顶部）
        self.trial_time_label = QLabel("")
        self.trial_time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.trial_time_label)
        
        # 指示灯区域
        indicator_group = QGroupBox("物料指示灯")
        indicator_layout = QVBoxLayout()
        
        # 第一行指示灯 (1-4)
        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(20)
        # 第二行指示灯 (5-8)
        row2_layout = QHBoxLayout()
        row2_layout.setSpacing(20)
        
        self.indicators = []
        for i in range(8):
            indicator_widget = QWidget()
            inner_layout = QVBoxLayout(indicator_widget)
            inner_layout.setAlignment(Qt.AlignCenter)
            
            label = QLabel(f"{i+1}#")
            label.setAlignment(Qt.AlignCenter)
            
            indicator = QLabel()
            indicator.setFixedSize(30, 30)
            indicator.setStyleSheet("background-color: gray; border-radius: 15px;")
            self.indicators.append(indicator)
            
            inner_layout.addWidget(indicator)
            inner_layout.addWidget(label)
            
            if i < 4:
                row1_layout.addWidget(indicator_widget)
            else:
                row2_layout.addWidget(indicator_widget)
        
        indicator_layout.addLayout(row1_layout)
        indicator_layout.addLayout(row2_layout)
        indicator_group.setLayout(indicator_layout)
        layout.addWidget(indicator_group)
        
        # 当前状态
        status_group = QGroupBox("当前状态")
        status_layout = QVBoxLayout()
        self.current_string_label = QLabel("当前字符串: --")
        status_layout.addWidget(self.current_string_label)
        self.register_value_label = QLabel("40001寄存器值: --")
        status_layout.addWidget(self.register_value_label)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # 预制字符串配置
        config_group = QGroupBox("预制字符串配置")
        config_layout = QGridLayout()
        config_layout.addWidget(QLabel("序号"), 0, 0)
        config_layout.addWidget(QLabel("物料字符串"), 0, 1)
        
        self.preset_edits = []
        # 初始值: E280110570000214EAB502A5 ~ E280110570000284EAB502A5
        # 第15位从1递增到8
        base_str = "E2801105700002"
        suffix_str = "4EAB502A5"
        for i in range(8):
            label = QLabel(f"{i+1}")
            edit = QLineEdit()
            # 生成初始值，第15位从1到8
            preset_str = base_str + str(i + 1) + suffix_str
            edit.setText(preset_str)
            self.preset_edits.append(edit)
            config_layout.addWidget(label, i+1, 0)
            config_layout.addWidget(edit, i+1, 1)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        self.setLayout(layout)
        
    def update_indicators(self, register_value):
        """更新指示灯状态"""
        for i, indicator in enumerate(self.indicators):
            if register_value == i + 1:
                indicator.setStyleSheet("background-color: green; border-radius: 15px;")
            else:
                indicator.setStyleSheet("background-color: gray; border-radius: 15px;")
        
    def update_status(self, text, register_value):
        """更新状态显示"""
        self.current_string_label.setText(f"当前字符串: {text}")
        self.register_value_label.setText(f"40001寄存器值: {register_value}")
        
    def get_preset_strings(self):
        """获取8个预制字符串"""
        return [edit.text().strip() for edit in self.preset_edits]
    
    def update_trial_time(self, time_str):
        """更新试用时间显示"""
        self.trial_time_label.setText(f"<font color='red'>{time_str}</font>")
