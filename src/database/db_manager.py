"""
数据库管理器
负责数据库连接和数据操作
"""

import sqlite3
from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "data/bd2.db"):
        """
        初始化数据库管理器
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.connection = None
        
    def connect(self):
        """连接数据库"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            logger.info(f"数据库连接成功：{self.db_path}")
            
            # 初始化表
            self._init_tables()
            
        except Exception as e:
            logger.error(f"数据库连接失败：{e}")
            raise
    
    def _init_tables(self):
        """初始化数据库表"""
        try:
            cursor = self.connection.cursor()
            
            # 原始数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS raw_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    title TEXT,
                    content TEXT,
                    location TEXT,
                    company TEXT,
                    position TEXT,
                    publish_date TEXT,
                    url TEXT,
                    crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT
                )
            ''')
            
            # 清洗后数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cleaned_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    raw_data_id INTEGER,
                    company TEXT,
                    position TEXT,
                    location TEXT,
                    location_priority INTEGER,
                    contact_info TEXT,
                    quality_score REAL,
                    processed_at TIMESTAMP,
                    FOREIGN KEY (raw_data_id) REFERENCES raw_data(id)
                )
            ''')
            
            # 邮件发送记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS email_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recipient_email TEXT NOT NULL,
                    recipient_name TEXT,
                    template_type TEXT,
                    subject TEXT,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    success BOOLEAN,
                    error_message TEXT,
                    opened BOOLEAN DEFAULT FALSE,
                    opened_at TIMESTAMP,
                    replied BOOLEAN DEFAULT FALSE,
                    replied_at TIMESTAMP
                )
            ''')
            
            # 日报记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS daily_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_date DATE NOT NULL,
                    total_crawled INTEGER,
                    total_cleaned INTEGER,
                    total_emails_sent INTEGER,
                    success_rate REAL,
                    summary TEXT,
                    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.connection.commit()
            logger.info("数据库表初始化完成")
            
        except Exception as e:
            logger.error(f"初始化数据库表失败：{e}")
            raise
    
    def save_raw_data(self, data: List[Dict]) -> List[int]:
        """
        保存原始数据
        
        Args:
            data: 原始数据列表
            
        Returns:
            保存的数据ID列表
        """
        if not self.connection:
            self.connect()
        
        ids = []
        cursor = self.connection.cursor()
        
        for item in data:
            try:
                cursor.execute('''
                    INSERT INTO raw_data 
                    (source, title, content, location, company, position, publish_date, url, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    item.get('source', ''),
                    item.get('title', ''),
                    item.get('content', ''),
                    item.get('location', ''),
                    item.get('company', ''),
                    item.get('position', ''),
                    item.get('publish_date', ''),
                    item.get('url', ''),
                    str(item.get('metadata', {}))
                ))
                
                ids.append(cursor.lastrowid)
                
            except Exception as e:
                logger.error(f"保存原始数据失败：{e}, 数据：{item}")
        
        self.connection.commit()
        logger.info(f"保存 {len(ids)} 条原始数据")
        return ids
    
    def save_cleaned_data(self, data: List[Dict], raw_data_ids: List[int]) -> List[int]:
        """
        保存清洗后数据
        
        Args:
            data: 清洗后数据列表
            raw_data_ids: 对应的原始数据ID列表
            
        Returns:
            保存的数据ID列表
        """
        if len(data) != len(raw_data_ids):
            logger.warning(f"数据长度不匹配：清洗数据 {len(data)}，原始ID {len(raw_data_ids)}")
            return []
        
        ids = []
        cursor = self.connection.cursor()
        
        for i, item in enumerate(data):
            try:
                cursor.execute('''
                    INSERT INTO cleaned_data 
                    (raw_data_id, company, position, location, location_priority, contact_info, quality_score, processed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    raw_data_ids[i],
                    item.get('company', ''),
                    item.get('position', ''),
                    item.get('location', ''),
                    item.get('location_priority', 0),
                    str(item.get('contact_info', {})),
                    item.get('quality_score', 0),
                    item.get('processed_at', datetime.now().isoformat())
                ))
                
                ids.append(cursor.lastrowid)
                
            except Exception as e:
                logger.error(f"保存清洗数据失败：{e}, 数据：{item}")
        
        self.connection.commit()
        logger.info(f"保存 {len(ids)} 条清洗后数据")
        return ids
    
    def save_email_record(self, email_result: Dict) -> int:
        """
        保存邮件发送记录
        
        Args:
            email_result: 邮件发送结果
            
        Returns:
            记录ID
        """
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO email_records 
                (recipient_email, recipient_name, template_type, subject, success, error_message)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                email_result.get('recipient', ''),
                email_result.get('recipient_name', ''),
                email_result.get('template_type', 'general'),
                email_result.get('subject', ''),
                email_result.get('success', False),
                email_result.get('error', '')
            ))
            
            record_id = cursor.lastrowid
            self.connection.commit()
            
            logger.debug(f"保存邮件记录：{record_id}")
            return record_id
            
        except Exception as e:
            logger.error(f"保存邮件记录失败：{e}")
            return -1
    
    def save_daily_report(self, report: Dict) -> int:
        """
        保存日报记录
        
        Args:
            report: 日报数据
            
        Returns:
            记录ID
        """
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO daily_reports 
                (report_date, total_crawled, total_cleaned, total_emails_sent, success_rate, summary)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                report.get('date', datetime.now().date().isoformat()),
                report.get('total_crawled', 0),
                report.get('total_cleaned', 0),
                report.get('total_emails_sent', 0),
                report.get('success_rate', 0),
                str(report.get('summary', {}))
            ))
            
            record_id = cursor.lastrowid
            self.connection.commit()
            
            logger.info(f"保存日报记录：{record_id}")
            return record_id
            
        except Exception as e:
            logger.error(f"保存日报记录失败：{e}")
            return -1
    
    def get_today_crawled_count(self) -> int:
        """
        获取今日爬取数据数量
        
        Returns:
            数据数量
        """
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            today = datetime.now().date().isoformat()
            cursor.execute('''
                SELECT COUNT(*) as count FROM raw_data 
                WHERE DATE(crawled_at) = ?
            ''', (today,))
            
            result = cursor.fetchone()
            return result['count'] if result else 0
            
        except Exception as e:
            logger.error(f"获取今日爬取数量失败：{e}")
            return 0
    
    def get_email_stats(self, days: int = 7) -> Dict:
        """
        获取邮件统计信息
        
        Args:
            days: 统计天数
            
        Returns:
            统计信息
        """
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            # 获取最近N天的数据
            cursor.execute('''
                SELECT 
                    DATE(sent_at) as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as success,
                    SUM(CASE WHEN opened = 1 THEN 1 ELSE 0 END) as opened,
                    SUM(CASE WHEN replied = 1 THEN 1 ELSE 0 END) as replied
                FROM email_records
                WHERE DATE(sent_at) >= DATE('now', ?)
                GROUP BY DATE(sent_at)
                ORDER BY date DESC
            ''', (f'-{days} days',))
            
            results = cursor.fetchall()
            
            stats = {
                'days': days,
                'daily_stats': [],
                'total_sent': 0,
                'total_success': 0,
                'total_opened': 0,
                'total_replied': 0
            }
            
            for row in results:
                daily_stat = dict(row)
                stats['daily_stats'].append(daily_stat)
                
                stats['total_sent'] += daily_stat['total']
                stats['total_success'] += daily_stat['success']
                stats['total_opened'] += daily_stat['opened']
                stats['total_replied'] += daily_stat['replied']
            
            # 计算成功率
            if stats['total_sent'] > 0:
                stats['success_rate'] = round(stats['total_success'] / stats['total_sent'] * 100, 2)
                stats['open_rate'] = round(stats['total_opened'] / stats['total_sent'] * 100, 2)
                stats['reply_rate'] = round(stats['total_replied'] / stats['total_sent'] * 100, 2)
            else:
                stats['success_rate'] = stats['open_rate'] = stats['reply_rate'] = 0
            
            return stats
            
        except Exception as e:
            logger.error(f"获取邮件统计失败：{e}")
            return {}
    
    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            logger.info("数据库连接已关闭")
    
    def __del__(self):
        """析构函数，确保连接关闭"""
        self.close()