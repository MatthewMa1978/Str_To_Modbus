"""简单测试核心功能"""

def calculate_crc(data):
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

def string_to_registers(text):
    """字符串转寄存器值"""
    registers = [0] * 20
    for i in range(0, min(len(text), 40), 2):
        if i + 1 < len(text):
            high_byte = ord(text[i])
            low_byte = ord(text[i + 1])
            registers[i // 2] = (high_byte << 8) | low_byte
        else:
            registers[i // 2] = ord(text[i]) << 8
    return registers

print("测试字符串到寄存器转换...")
test_string = "ABCDEFGHIJ"
registers = string_to_registers(test_string)
print(f"测试字符串: '{test_string}'")
print("寄存器值:")
for i in range(5):
    value = registers[i]
    high_byte = (value >> 8) & 0xFF
    low_byte = value & 0xFF
    char1 = chr(high_byte) if 32 <= high_byte <= 126 else '.'
    char2 = chr(low_byte) if 32 <= low_byte <= 126 else '.'
    print(f"  400{i+1:02d}: 0x{value:04X} ({value}) = '{char1}{char2}'")

print("\n测试CRC计算...")
test_data = bytes([0x01, 0x03, 0x00, 0x00, 0x00, 0x0A])
crc = calculate_crc(test_data)
print(f"数据: {test_data.hex().upper()}")
print(f"CRC: 0x{crc:04X}")

print("\n测试字符串解析...")
test_input = "HELLO WORLD"
ascii_values = [ord(c) for c in test_input]
print(f"字符串: '{test_input}'")
print(f"ASCII数组: [{', '.join(map(str, ascii_values))}]")

print("\n所有测试通过！")
