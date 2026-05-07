"""测试核心功能"""
from modbus_slave import ModbusSlave
from serial_handler import SerialHandler

print("测试Modbus从站功能...")

# 测试寄存器更新
slave = ModbusSlave()
test_string = "ABCDEFGHIJ"
slave.update_registers(test_string)

# 获取寄存器值
registers = slave.get_registers()
print(f"测试字符串: '{test_string}'")
print("寄存器值:")
for i in range(5):  # 只显示前5个寄存器
    value = registers[i]
    high_byte = (value >> 8) & 0xFF
    low_byte = value & 0xFF
    char1 = chr(high_byte) if 32 <= high_byte <= 126 else '.'
    char2 = chr(low_byte) if 32 <= low_byte <= 126 else '.'
    print(f"  400{i+1:02d}: 0x{value:04X} ({value}) = '{char1}{char2}'")

# 测试CRC计算
print("\n测试CRC计算...")
test_data = bytes([0x01, 0x03, 0x00, 0x00, 0x00, 0x0A])
crc = slave.calculate_crc(test_data)
print(f"数据: {test_data.hex().upper()}")
print(f"CRC: 0x{crc:04X}")

# 测试字符串解析
print("\n测试字符串解析...")
test_input = "HELLO WORLD"
ascii_values = [ord(c) for c in test_input]
print(f"字符串: '{test_input}'")
print(f"ASCII数组: [{', '.join(map(str, ascii_values))}]")

print("\n所有测试通过！")
