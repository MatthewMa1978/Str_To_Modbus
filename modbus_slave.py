import serial
import threading
import time
from datetime import datetime
from PyQt5.QtCore import QObject, pyqtSignal


class ModbusSlave(QObject):
    """Modbus-RTU从站实现"""

    data_received = pyqtSignal(str, str)
    data_sent = pyqtSignal(str, str)
    error_occurred = pyqtSignal(str)
    status_changed = pyqtSignal(str)
    connection_lost = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.serial_port = None
        self.slave_address = 1
        self.running = False
        self.thread = None
        self.lock = threading.Lock()

        self.registers = [0] * 20

        self.rate_limit_enabled = True
        self.min_request_interval = 0.05
        self._last_request_time = {}

    def set_serial_params(self, port, baudrate=9600, bytesize=8, parity='N', stopbits=1):
        """设置串口参数"""
        self.port = port
        self.baudrate = baudrate
        self.bytesize = bytesize
        self.parity = parity
        self.stopbits = stopbits

    def set_slave_address(self, address):
        """设置从站地址"""
        self.slave_address = address

    def set_rate_limit(self, enabled=True, min_interval=0.05):
        """设置请求频率限制"""
        self.rate_limit_enabled = enabled
        self.min_request_interval = min_interval

    def update_registers(self, ascii_data, register_40001_value=None):
        """更新寄存器数据"""
        with self.lock:
            self.registers = [0] * 20

            if register_40001_value is not None:
                self.registers[0] = register_40001_value
            else:
                self.registers[0] = 0

            for i in range(0, min(len(ascii_data), 38), 2):
                reg_index = (i // 2) + 1
                if i + 1 < len(ascii_data):
                    high_byte = ord(ascii_data[i])
                    low_byte = ord(ascii_data[i + 1])
                    self.registers[reg_index] = (high_byte << 8) | low_byte
                else:
                    self.registers[reg_index] = ord(ascii_data[i]) << 8

    def get_registers(self):
        """获取当前寄存器值"""
        with self.lock:
            return self.registers.copy()

    def calculate_crc(self, data):
        """计算Modbus CRC校验"""
        crc = 0xFFFF
        for byte in data:
            crc ^= byte
            for _ in range(8):
                if crc & 0x0001:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1
        return crc

    def _check_rate_limit(self, slave_addr):
        """检查请求频率限制"""
        if not self.rate_limit_enabled:
            return True

        current_time = time.time()
        key = slave_addr

        if key in self._last_request_time:
            elapsed = current_time - self._last_request_time[key]
            if elapsed < self.min_request_interval:
                return False

        self._last_request_time[key] = current_time
        return True

    def start(self):
        """启动Modbus从站"""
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
            self._last_request_time = {}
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
        """停止Modbus从站"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
        self.status_changed.emit("已断开")

    def _run(self):
        """Modbus从站主循环"""
        while self.running:
            try:
                if not self.serial_port or not self.serial_port.is_open:
                    break

                if self.serial_port.in_waiting >= 8:
                    request = self.serial_port.read(8)

                    if len(request) >= 2:
                        function_code = request[1]
                        if function_code == 0x06:
                            additional = self.serial_port.read(2)
                            request += additional
                            crc_bytes = self.serial_port.read(2)
                            request += crc_bytes
                        elif function_code == 0x10:
                            if len(request) >= 7:
                                byte_count = request[6]
                                additional = self.serial_port.read(byte_count + 2)
                                request += additional
                        else:
                            pass

                    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
                    hex_data = ' '.join([f'{b:02X}' for b in request])
                    self.data_received.emit(timestamp, hex_data)

                    response = self._process_request(request)
                    if response:
                        self.serial_port.write(response)
                        self.serial_port.flush()

                        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
                        hex_data = ' '.join([f'{b:02X}' for b in response])
                        self.data_sent.emit(timestamp, hex_data)
                else:
                    time.sleep(0.001)

            except serial.SerialException as e:
                self.error_occurred.emit(f"串口{self.port}异常: {str(e)}")
                self.status_changed.emit("异常: 连接断开")
                self.connection_lost.emit()
                break
            except Exception as e:
                self.error_occurred.emit(f"Modbus从站运行时错误: {str(e)}")
                time.sleep(0.1)

        self.running = False
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()

    def _process_request(self, request):
        """处理Modbus请求并生成响应"""
        if len(request) < 8:
            return None

        slave_addr = request[0]
        function_code = request[1]

        if slave_addr != self.slave_address:
            return None

        if not self._check_rate_limit(slave_addr):
            return None

        crc_received = (request[-1] << 8) | request[-2]
        crc_calculated = self.calculate_crc(request[:-2])
        crc_calc_le = (crc_calculated & 0xFF) | ((crc_calculated >> 8) & 0xFF) << 8
        if crc_received != crc_calc_le:
            return None

        if function_code == 0x03 and len(request) >= 8:
            start_addr = (request[2] << 8) | request[3]
            quantity = (request[4] << 8) | request[5]

            if start_addr < 0 or start_addr + quantity > 20:
                return self._create_exception_response(slave_addr, function_code, 0x02)

            with self.lock:
                response_data = []
                for i in range(start_addr, start_addr + quantity):
                    response_data.append((self.registers[i] >> 8) & 0xFF)
                    response_data.append(self.registers[i] & 0xFF)

            response = [slave_addr, function_code, len(response_data)] + response_data
            crc = self.calculate_crc(response)
            response.append(crc & 0xFF)
            response.append((crc >> 8) & 0xFF)

            return bytes(response)

        else:
            return self._create_exception_response(slave_addr, function_code, 0x01)

    def _create_exception_response(self, slave_addr, function_code, exception_code):
        """创建异常响应帧"""
        response = [slave_addr, function_code | 0x80, exception_code]
        crc = self.calculate_crc(response)
        response.append(crc & 0xFF)
        response.append((crc >> 8) & 0xFF)
        return bytes(response)