# PySpark数据清洗工具

## 项目说明

使用PySpark从MySQL读取原始数据，进行清洗后写入clean表。

## 环境要求

- Python 3.8+
- MySQL 5.7+
- MySQL JDBC驱动 (mysql-connector-j-8.0.33.jar)

## 文件说明

```
crawler/
├── clean_data.py              # 数据清洗主脚本
├── download_jdbc.ps1          # JDBC驱动下载脚本
├── start_clean.bat           # 一键启动脚本
├── requirements.txt          # Python依赖
└── mysql-connector-j-8.0.33.jar  # MySQL驱动（需下载）
```

## 快速开始

### 方法1：一键启动（推荐）

```bash
cd crawler
start_clean.bat
```

### 方法2：手动安装

#### 步骤1：下载MySQL JDBC驱动

```powershell
cd crawler
powershell -ExecutionPolicy Bypass -File download_jdbc.ps1
```

或者手动下载：
- 下载地址：https://repo1.maven.org/maven2/com/mysql/mysql-connector-j/8.0.33/mysql-connector-j-8.0.33.jar
- 保存为：`mysql-connector-j-8.0.33.jar`
- 放到：`crawler/` 目录

#### 步骤2：安装PySpark

```bash
pip install pyspark
```

#### 步骤3：运行清洗脚本

```bash
python clean_data.py
```

## 功能特性

### 1. 数据清洗规则

- 过滤 `content` 长度小于100的记录
- 过滤 `title` 为空或仅包含空格的记录
- 过滤 `source_url` 为空或仅包含空格的记录
- 过滤 `hash` 为空的记录
- 去除首尾空格

### 2. 数据输出

- 目标表：`raw_data_clean`
- 添加字段：`status='cleaned'`
- 添加字段：`cleaned_at` (清洗时间)

### 3. 统计报告

```
============================================================
数据清洗统计
============================================================
清洗前数据量:  150
清洗后数据量:  120
过滤掉脏数据:  30
数据保留率:    80.00%
============================================================
```

## MySQL配置

在 `clean_data.py` 中修改配置：

```python
config = {
    'mysql_host': 'localhost',
    'mysql_port': 3306,
    'mysql_user': 'root',
    'mysql_password': '12345678',
    'mysql_database': 'annotation_system',
    'jdbc_url': 'jdbc:mysql://localhost:3306/annotation_system?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true',
    'jdbc_driver_path': 'mysql-connector-j-8.0.33.jar'
}
```

## 数据库表结构

### 源表：raw_data

```sql
CREATE TABLE raw_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500),
    content TEXT,
    source_url VARCHAR(1000),
    published_at DATETIME,
    hash VARCHAR(64),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 目标表：raw_data_clean

```sql
CREATE TABLE raw_data_clean (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500),
    content TEXT,
    source_url VARCHAR(1000),
    published_at DATETIME,
    hash VARCHAR(64) UNIQUE,
    status VARCHAR(20) DEFAULT 'cleaned',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    cleaned_at DATETIME,
    INDEX idx_hash (hash),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

## 常见问题

### Q1: JDBC驱动下载失败？

**解决方法**：
1. 手动下载：访问 https://repo1.maven.org/maven2/com/mysql/mysql-connector-j/8.0.33/mysql-connector-j-8.0.33.jar
2. 保存为 `mysql-connector-j-8.0.33.jar`
3. 放到 `crawler/` 目录

### Q2: PySpark安装失败？

**解决方法**：
```bash
pip install --upgrade pip
pip install pyspark
```

### Q3: Java版本问题？

PySpark需要Java 8或更高版本。检查Java版本：
```bash
java -version
```

如果没有安装Java，可以：
1. 下载安装：https://adoptium.net/
2. 或设置环境变量指向Java安装目录

### Q4: 内存不足？

修改 `clean_data.py` 中的内存配置：
```python
.config("spark.driver.memory", "4g")  # 增加内存
```

### Q5: PyMySQL vs PySpark选择？

| 特性 | PyMySQL | PySpark |
|------|---------|---------|
| 安装难度 | 简单 | 较复杂 |
| 数据量 | <100万条 | 100万+条 |
| 性能 | 一般 | 优秀 |
| 依赖 | PyMySQL | Java + Spark |

**建议**：
- 数据量 < 100万条：使用 `clean_data_simple.py` (PyMySQL)
- 数据量 > 100万条：使用 `clean_data.py` (PySpark)

## 输出示例

```
============================================================
  数据清洗工具 - PySpark
============================================================

✓ Spark会话创建成功
✓ 数据表结构已定义（将在首次写入时创建）

正在读取原始数据...
✓ 成功从 raw_data 读取 150 条记录

开始数据清洗...
清洗前数据量: 150

============================================================
数据清洗统计
============================================================
清洗前数据量:  150
清洗后数据量:  120
过滤掉脏数据:  30
数据保留率:    80.00%
============================================================

清洗后数据样例 (前5条):
------------------------------------------------------------
+--------------------+--------------------+...+--------------------+
|                title|             content|...|                hash|
+--------------------+--------------------+...+--------------------+
| Example News Title | Lorem ipsum dolor...|...| a1b2c3d4e5f6...|
+--------------------+--------------------+...+--------------------+
only showing top 5

------------------------------------------------------------

正在写入清洗后的数据...
✓ 成功写入 120 条记录到 raw_data_clean

============================================================
  数据清洗完成！
============================================================

✓ Spark会话已关闭
```

## 许可

MIT License
