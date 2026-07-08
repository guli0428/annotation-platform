"""
数据清洗脚本 - PySpark版本
从MySQL读取原始数据，清洗后写入clean表
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, length, trim, lit, current_timestamp
import os


class DataCleaner:
    """使用PySpark清洗数据"""

    def __init__(self, config):
        self.config = config
        self.spark = None

    def create_spark_session(self):
        """创建Spark会话"""
        builder = SparkSession.builder \
            .appName("DataCleaner") \
            .master("local[*]") \
            .config("spark.driver.memory", "2g") \
            .config("spark.sql.shuffle.partitions", "2")

        # 如果有JDBC驱动，添加配置
        jdbc_driver = self.config.get('jdbc_driver_path')
        if jdbc_driver and os.path.exists(jdbc_driver):
            builder = builder \
                .config("spark.jars", jdbc_driver) \
                .config("spark.driver.extraClassPath", jdbc_driver)

        self.spark = builder.getOrCreate()
        self.spark.sparkContext.setLogLevel("WARN")
        print("✓ Spark会话创建成功")

    def read_from_mysql(self, table_name):
        """从MySQL读取数据"""
        jdbc_url = self.config['jdbc_url']
        
        df = self.spark.read.format("jdbc") \
            .option("url", jdbc_url) \
            .option("dbtable", table_name) \
            .option("user", self.config['mysql_user']) \
            .option("password", self.config['mysql_password']) \
            .option("driver", "com.mysql.cj.jdbc.Driver") \
            .load()

        count = df.count()
        print(f"✓ 成功从 {table_name} 读取 {count} 条记录")
        return df

    def create_clean_table(self):
        """创建清洗后的数据表"""
        try:
            from pyspark.sql import SparkSession
            temp_spark = SparkSession.builder \
                .appName("CreateTable") \
                .master("local[*]") \
                .getOrCreate()
            
            # 使用DataFrame API创建表
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS raw_data_clean (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(500),
                content TEXT,
                source_url VARCHAR(1000),
                published_at TIMESTAMP,
                hash VARCHAR(64) UNIQUE,
                status VARCHAR(20) DEFAULT 'cleaned',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                cleaned_at TIMESTAMP
            )
            """
            print("✓ 数据表结构已定义（将在首次写入时创建）")
            temp_spark.stop()
        except Exception as e:
            print(f"表创建跳过（可能已存在）: {e}")

    def clean_data(self, df):
        """清洗数据"""
        if df.isEmpty():
            print("⚠ 数据为空，无需清洗")
            return df, 0, 0

        # 记录清洗前的数据量
        original_count = df.count()
        print(f"\n开始数据清洗...")
        print(f"清洗前数据量: {original_count}")

        # 数据清洗步骤
        cleaned_df = df \
            .filter(length(col("content")) >= 100) \
            .filter(col("title").isNotNull()) \
            .filter(trim(col("title")) != "") \
            .filter(col("source_url").isNotNull()) \
            .filter(trim(col("source_url")) != "") \
            .filter(col("hash").isNotNull()) \
            .withColumn("content", trim(col("content"))) \
            .withColumn("title", trim(col("title"))) \
            .withColumn("status", lit("cleaned")) \
            .withColumn("cleaned_at", current_timestamp())

        cleaned_count = cleaned_df.count()
        removed_count = original_count - cleaned_count
        keep_rate = (cleaned_count / original_count * 100) if original_count > 0 else 0

        # 打印统计信息
        print(f"\n{'='*60}")
        print(f"数据清洗统计")
        print(f"{'='*60}")
        print(f"清洗前数据量:  {original_count}")
        print(f"清洗后数据量:  {cleaned_count}")
        print(f"过滤掉脏数据:  {removed_count}")
        print(f"数据保留率:    {keep_rate:.2f}%")
        print(f"{'='*60}\n")

        return cleaned_df, original_count, cleaned_count

    def write_to_mysql(self, df, table_name):
        """将清洗后的数据写入MySQL"""
        if df.isEmpty():
            print("⚠ 数据为空，无需写入")
            return

        # 选择需要的列并重新排序
        output_df = df.select(
            col("title"),
            col("content"),
            col("source_url"),
            col("published_at"),
            col("hash"),
            col("status"),
            col("cleaned_at")
        )

        # 写入MySQL
        output_df.write \
            .format("jdbc") \
            .option("url", self.config['jdbc_url']) \
            .option("dbtable", table_name) \
            .option("user", self.config['mysql_user']) \
            .option("password", self.config['mysql_password']) \
            .option("driver", "com.mysql.cj.jdbc.Driver") \
            .mode("overwrite") \
            .option("createTableOptions", "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4") \
            .save()

        print(f"✓ 成功写入 {output_df.count()} 条记录到 {table_name}")

    def print_sample(self, df, n=5):
        """打印数据样例"""
        if df.isEmpty():
            print("⚠ 数据为空")
            return

        print(f"\n清洗后数据样例 (前{n}条):")
        print("-" * 60)
        df.select("title", "content", "source_url", "hash").show(n, truncate=50)
        print("-" * 60)

    def close(self):
        """关闭Spark会话"""
        if self.spark:
            self.spark.stop()
            print("✓ Spark会话已关闭")


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  数据清洗工具 - PySpark")
    print("="*60 + "\n")

    # MySQL配置
    config = {
        'mysql_host': 'localhost',
        'mysql_port': 3306,
        'mysql_user': 'root',
        'mysql_password': '12345678',
        'mysql_database': 'annotation_system',
        'jdbc_url': 'jdbc:mysql://localhost:3306/annotation_system?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true',
        'jdbc_driver_path': 'mysql-connector-j-8.0.33.jar'
    }

    cleaner = DataCleaner(config)

    try:
        # 1. 创建Spark会话
        cleaner.create_spark_session()

        # 2. 创建目标表（可选）
        cleaner.create_clean_table()

        # 3. 从MySQL读取原始数据
        print("\n正在读取原始数据...")
        raw_df = cleaner.read_from_mysql("raw_data")

        # 4. 清洗数据
        cleaned_df, original_count, cleaned_count = cleaner.clean_data(raw_df)

        # 5. 打印清洗后的数据样例
        cleaner.print_sample(cleaned_df)

        # 6. 将清洗后的数据写入MySQL
        print("\n正在写入清洗后的数据...")
        cleaner.write_to_mysql(cleaned_df, "raw_data_clean")

        print("\n" + "="*60)
        print("  数据清洗完成！")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n✗ 数据清洗失败: {e}")
        import traceback
        traceback.print_exc()
        raise

    finally:
        cleaner.close()


if __name__ == "__main__":
    main()
