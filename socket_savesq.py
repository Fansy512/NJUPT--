import socket
import json
import sqlite3
from datetime import datetime


# 初始化本地SQLite数据库（增加异常捕获）
def init_db():
    try:
        conn = sqlite3.connect("D:\86133\APPs\VMware\sensor_visual\identifier.sqlite")
        cursor = conn.cursor()
        # 创建存储表（Gas值+时间）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS SensorData (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gas INTEGER NOT NULL,
                time TEXT NOT NULL
            )
        ''')
        conn.commit()
        print("数据库初始化成功，表SensorData已创建/存在")
        conn.close()
    except Exception as e:
        print(f"数据库初始化失败：{e}")


# 插入数据到数据库（增加异常捕获+调试打印）
def insert_data(gas, time_str):
    try:
        conn = sqlite3.connect("D:\86133\APPs\VMware\sensor_visual\identifier.sqlite")
        cursor = conn.cursor()
        # 执行插入（参数化查询避免SQL注入）
        cursor.execute('INSERT INTO SensorData (gas, time) VALUES (?, ?)', (gas, time_str))
        conn.commit()  # 必须提交事务，否则数据不会持久化
        print(f"✅ 数据成功写入数据库：Gas={gas}, Time={time_str}")
        conn.close()
    except sqlite3.Error as e:
        print(f"❌ 数据库插入失败（SQLite错误）：{e}")
    except Exception as e:
        print(f"❌ 数据库插入失败（其他错误）：{e}")


# Socket服务器（接收数据+解析+存储，优化完整数据接收）
def socket_server():
    # 先初始化数据库，确保表存在
    init_db()

    HOST = '0.0.0.0'  # 监听所有网络接口
    PORT = 8888  # 与ARM端端口保持一致

    # 创建Socket并设置端口复用（避免重启报错）
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        print(f"📡 Socket服务器已启动，监听 {HOST}:{PORT}")
        print("等待ARM设备连接并发送数据...\n")

        while True:
            conn, addr = s.accept()
            with conn:
                print(f"\n🔌 新连接：{addr}")
                # 循环接收完整数据（解决单次recv截断问题）
                recv_data = b''
                while True:
                    chunk = conn.recv(1024)
                    if not chunk:  # 连接关闭
                        break
                    recv_data += chunk
                    # 假设ARM发送的JSON以换行符结尾（匹配ARM端的发送格式）
                    if b'\n' in chunk:
                        break

                if recv_data:
                    print(f"原始接收数据：{recv_data.decode().strip()}")
                    # 解析JSON数据（增强异常捕获）
                    try:
                        sensor_data = json.loads(recv_data.decode().strip())
                        # 验证必要字段是否存在
                        if 'Gas' not in sensor_data or 'Time' not in sensor_data:
                            print("❌ JSON数据缺少必要字段（Gas/Time）")
                            continue
                        # 提取数据
                        gas = sensor_data['Gas']
                        time_str = sensor_data['Time']
                        print(f"解析后数据：Gas={gas}, Time={time_str}")
                        # 写入数据库
                        insert_data(gas, time_str)
                    except json.JSONDecodeError:
                        print("❌ JSON解析失败（数据格式错误）")
                    except KeyError as e:
                        print(f"❌ JSON字段缺失：{e}")
                    except Exception as e:
                        print(f"❌ 数据处理异常：{e}")
                else:
                    print("❌ 未接收到有效数据")


if __name__ == '__main__':
    try:
        socket_server()
    except KeyboardInterrupt:
        print("\n🛑 服务器被手动终止")
    except Exception as e:
        print(f"🛑 服务器启动失败：{e}")