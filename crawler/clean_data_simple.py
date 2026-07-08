"""
数据清洗脚本 - 使用pandas和pymysql
从raw_data表读取数据，清洗后写入raw_data_clean表
"""

import pymysql
import pandas as pd
from datetime import datetime


class DataCleaner:
    """使用pandas和pymysql清洗数据"""

    def __init__(self, config):
        self.config = config
        self.connection = None

    def connect(self):
        """连接MySQL数据库"""
        try:
            self.connection = pymysql.connect(
                host=self.config['mysql_host'],
                port=self.config['mysql_port'],
                user=self.config['mysql_user'],
                password=self.config['mysql_password'],
                database=self.config['mysql_database'],
                charset=self.config.get('mysql_charset', 'utf8mb4')
            )
            print("✓ 数据库连接成功")
            return True
        except Exception as e:
            print(f"✗ 数据库连接失败: {e}")
            return False

    def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            self.connection.close()
            print("✓ 数据库连接已关闭")

    def create_table(self):
        """创建清洗后的数据表"""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS raw_data_clean (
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
        
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(create_table_sql)
                self.connection.commit()
                print("✓ 数据表 raw_data_clean 已创建/存在")
        except Exception as e:
            print(f"✗ 创建表失败: {e}")
            raise

    def read_from_mysql(self, table_name):
        """从MySQL读取数据"""
        try:
            sql = f"SELECT * FROM {table_name}"
            df = pd.read_sql(sql, self.connection)
            print(f"✓ 成功从 {table_name} 读取 {len(df)} 条记录")
            return df
        except Exception as e:
            print(f"✗ 读取数据失败: {e}")
            raise

    def clean_data(self, df):
        """清洗数据"""
        if df.empty:
            print("⚠ 数据为空，无需清洗")
            return df, 0, 0

        # 记录清洗前的数据量
        original_count = len(df)
        print(f"\n开始数据清洗...")
        print(f"清洗前数据量: {original_count}")

        # 数据清洗步骤
        # 1. 过滤content长度小于100的记录
        df_cleaned = df[df['content'].str.len() >= 100].copy()
        
        # 2. 过滤title为空的记录
        df_cleaned = df_cleaned[df_cleaned['title'].notna()]
        df_cleaned = df_cleaned[df_cleaned['title'].str.strip() != '']
        
        # 3. 过滤source_url为空的记录
        df_cleaned = df_cleaned[df_cleaned['source_url'].notna()]
        df_cleaned = df_cleaned[df_cleaned['source_url'].str.strip() != '']
        
        # 4. 过滤hash为空的记录
        df_cleaned = df_cleaned[df_cleaned['hash'].notna()]
        
        # 5. 去除首尾空格
        df_cleaned['content'] = df_cleaned['content'].str.strip()
        df_cleaned['title'] = df_cleaned['title'].str.strip()
        
        # 6. 添加清洗标记
        df_cleaned['status'] = 'cleaned'
        df_cleaned['cleaned_at'] = datetime.now()

        # 记录清洗后的数据量
        cleaned_count = len(df_cleaned)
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

        return df_cleaned, original_count, cleaned_count

    def write_to_mysql(self, df, table_name, if_exists='replace'):
        """将清洗后的数据写入MySQL"""
        if df.empty:
            print("⚠ 数据为空，无需写入")
            return

        try:
            # 使用 chunksize 分批写入，避免内存溢出
            chunksize = 1000
            total_written = 0
            
            for i, chunk in enumerate(range(0, len(df), chunksize)):
                chunk_df = df.iloc[chunk:chunk + chunksize]
                
                # 使用 INSERT IGNORE 避免重复插入
                for _, row in chunk_df.iterrows():
                    sql = f"""
                    INSERT IGNORE INTO {table_name} 
                    (title, content, source_url, published_at, hash, status, cleaned_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """
                    with self.connection.cursor() as cursor:
                        cursor.execute(sql, (
                            row['title'],
                            row['content'],
                            row['source_url'],
                            row.get('published_at'),
                            row['hash'],
                            row['status'],
                            row['cleaned_at']
                        ))
                
                self.connection.commit()
                total_written += len(chunk_df)
                print(f"  已写入 {total_written}/{len(df)} 条记录...")

            print(f"✓ 成功写入 {total_written} 条记录到 {table_name}")

        except Exception as e:
            self.connection.rollback()
            print(f"✗ 写入数据失败: {e}")
            raise

    def print_sample(self, df, n=5):
        """打印数据样例"""
        if df.empty:
            print("⚠ 数据为空")
            return
        
        print(f"\n清洗后数据样例 (前{n}条):")
        print("-" * 60)
        for i, row in df.head(n).iterrows():
            print(f"\n[ID: {row.get('id', 'N/A')}]")
            print(f"标题: {row['title'][:50]}..." if len(str(row['title'])) > 50 else f"标题: {row['title']}")
            print(f"内容长度: {len(str(row['content']))} 字符")
            print(f"URL: {row['source_url'][:50]}..." if len(str(row['source_url'])) > 50 else f"URL: {row['source_url']}")
            print(f"Hash: {row['hash'][:20]}...")
        print("-" * 60)


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  数据清洗工具 - Pandas + PyMySQL")
    print("="*60 + "\n")

    # MySQL配置
    config = {
        'mysql_host': 'localhost',
        'mysql_port': 3306,
        'mysql_user': 'root',
        'mysql_password': '12345678',
        'mysql_database': 'annotation_system',
        'mysql_charset': 'utf8mb4'
    }

    cleaner = DataCleaner(config)

    try:
        # 1. 连接数据库
        if not cleaner.connect():
            return

        # 2. 创建目标表
        cleaner.create_table()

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
        raise

    finally:
        cleaner.disconnect()


if __name__ == "__main__":
    main()
