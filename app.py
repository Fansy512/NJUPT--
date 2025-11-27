from flask import Flask, render_template, jsonify
import sqlite3

app = Flask(__name__)

# 从本地数据库读取传感器数据
def get_sensor_data():
    conn = sqlite3.connect("identifier.sqlite")
    cursor = conn.cursor()
    # 按时间排序取数据
    cursor.execute("SELECT time, gas FROM SensorData ORDER BY time")
    data = cursor.fetchall()
    conn.close()
    # 格式转换为前端可用的列表
    return [{"time": row[0], "gas": row[1]} for row in data]

# 前端页面路由
@app.route('/')
def index():
    return render_template('index.html')

# 数据接口（返回JSON格式数据）
@app.route('/api/data')
def api_data():
    data = get_sensor_data()
    return jsonify(data)

if __name__ == '__main__':
    # 允许局域网访问，端口5000
    app.run(host='0.0.0.0', port=5000, debug=True)