import serial
import threading
import time
from datetime import datetime
from PyQt5.QtCore import QObject, pyqtSignal


class SerialHandler(QObject):
    """串口通信处理器 - 用于输入串口(连接扫码枪)"""

    data_received = pyqtSignal(str, str, str)
    error_occurred = pyqtSignal(str)
    status_changed = pyqtSignal(str)
    string_parsed = pyqtSignal(str)
    connection_lost = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.serial_port = None
        self.running = False
        self.thread = None
        self.buffer = b''
        self.lock = threading.Lock()

        self.receive_mode = 'delimiter'
        self.delimiter = b'\r\n'
        self.fixed_length = 20

        self.last_string = ''
        self.update_interval = 1.0
        self.last_update_time = 0

    def set_serial_params(self, port, baudrate=9600, bytesize=8, parity='N', stopbits=1):
        """设置串口参数"""
        self.port = port
        self.baudrate = baudrate
        self.bytesize = bytesize
        self.parity = parity
        self.stopbits = stopbits

    def set_receive_mode(self, mode, delimiter='\r\n', fixed_length=20):
        """设置接收模式"""
        self.receive_mode = mode
        if mode == 'delimiter':
            self.delimiter = delimiter.encode().decode('unicode_escape').encode()
        else:
            self.fixed_length = fixed_length

    def set_update_interval(self, interval_ms):
        """设置数据更新间隔(毫秒)"""
        self.update_interval = interval_ms / 1000.0

    def start(self):
        """启动串口监听"""
        try:
            parity_map = {'N': serial.PARITY_NONE, 'E': serial.PARITY_EVEN,
                         'O': serial.PARITY_ODD, 'M': serial.PARITY_MARK,
                         'S': serial.PARITY_SPACE}

            self.serial_port = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=self.bytesize,
                parity=parity_map.get(self.parity, serial.PARITY_NONE),
                stopbits=self.stopbits,
                timeout=0.1
            )

            self.running = True
            self.buffer = b''
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
            self.status_changed.emit("已连接 " + self.port)
            return True

        except serial.SerialException as e:
            error_msg = str(e)
            if "拒绝访问" in error_msg or "Access is denied" in error_msg:
                self.error_occurred.emit(f"串口{self.port}已被占用，请检查是否有其他程序正在使用该串口")
            elif "找不到" in error_msg or "could not open" in error_msg.lower():
                self.error_occurred.emit(f"串口{self.port}不存在，请检查串口号是否正确")
            elif "PermissionError" in error_msg or "Permission denied" in error_msg:
                self.error_occurred.emit(f"串口{self.port}权限不足，请以管理员身份运行程序，或检查蓝牙串口是否已断开连接")
            elif "没有发挥作用" in error_msg or "not functioning" in error_msg.lower():
                self.error_occurred.emit(f"串口{self.port}设备异常，请检查设备驱动或尝试重新连接蓝牙设备")
            else:
                self.error_occurred.emit(f"打开串口{self.port}失败: {error_msg}")
            return False
        except Exception as e:
            self.error_occurred.emit(f"打开串口{self.port}时发生未知错误: {str(e)}")
            return False

    def stop(self):
        """停止串口监听"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
        self.status_changed.emit("已断开")

    def send_test_data(self, data):
        """发送测试数据"""
        if not self.running:
            self.error_occurred.emit("网关未启动，请先启动网关")
            return False

        try:
            frame = data.encode('ascii')
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            hex_data = ' '.join([f'{b:02X}' for b in frame])
            decoded_str = data
            self.data_received.emit(timestamp, hex_data, decoded_str)
            self._handle_frame(frame)
            return True
        except Exception as e:
            self.error_occurred.emit(f"发送测试数据失败: {str(e)}")
            return False

    def _run(self):
        """串口监听主循环"""
        while self.running:
            try:
                if not self.serial_port or not self.serial_port.is_open:
                    break

                available = self.serial_port.in_waiting
                if available > 0:
                    data = self.serial_port.read(available)
                    with self.lock:
                        self.buffer += data
                    self._process_buffer()
                else:
                    with self.lock:
                        if self.buffer and self.receive_mode == 'fixed_length':
                            if len(self.buffer) >= self.fixed_length:
                                self._process_buffer()
                    time.sleep(0.001)

            except serial.SerialException as e:
                self.error_occurred.emit(f"串口{self.port}异常: {str(e)}")
                self.status_changed.emit("异常: 连接断开")
                self.connection_lost.emit()
                break
            except Exception as e:
                self.error_occurred.emit(f"串口监听运行时错误: {str(e)}")
                time.sleep(0.1)

        self.running = False
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()

    def _process_buffer(self):
        """处理接收缓冲区"""
        with self.lock:
            if self.receive_mode == 'delimiter':
                while True:
                    idx = self.buffer.find(self.delimiter)
                    if idx == -1:
                        break
                    frame = self.buffer[:idx]
                    self.buffer = self.buffer[idx + len(self.delimiter):]
                    if frame:
                        self._handle_frame(frame)
            else:
                while len(self.buffer) >= self.fixed_length:
                    frame = self.buffer[:self.fixed_length]
                    self.buffer = self.buffer[self.fixed_length:]
                    self._handle_frame(frame)

    def _handle_frame(self, frame):
        """处理接收到的数据帧"""
        try:
            try:
                decoded_str = frame.decode('ascii')
            except:
                decoded_str = frame.decode('utf-8', errors='replace')

            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            hex_data = ' '.join([f'{b:02X}' for b in frame])
            self.data_received.emit(timestamp, hex_data, decoded_str)

            current_time = time.time()
            if decoded_str != self.last_string or (current_time - self.last_update_time) >= self.update_interval:
                self.last_string = decoded_str
                self.last_update_time = current_time
                self.string_parsed.emit(decoded_str)

        except Exception as e:
            self.error_occurred.emit(f"处理数据帧错误: {str(e)}")