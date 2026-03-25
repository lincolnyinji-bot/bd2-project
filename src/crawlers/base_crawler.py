"""
基础爬虫类
所有具体爬虫的基类
"""

import asyncio
import aiohttp
from typing import Dict, List, Optional
from loguru import logger


class BaseCrawler:
    """基础爬虫类"""
    
    def __init__(self, name: str, config: Dict):
        """
        初始化爬虫
        
        Args:
            name: 爬虫名称
            config: 爬虫配置
        """
        self.name = name
        self.config = config
        self.session = None
        self.results = []
        
    async def initialize(self):
        """初始化爬虫会话"""
        try:
            self.session = aiohttp.ClientSession(
                headers={
                    'User-Agent': self.config.get('user_agent', 
                        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
                },
                timeout=aiohttp.ClientTimeout(total=self.config.get('timeout', 30))
            )
            logger.info(f"爬虫 {self.name} 初始化成功")
        except Exception as e:
            logger.error(f"爬虫 {self.name} 初始化失败: {e}")
            raise
    
    async def fetch(self, url: str) -> Optional[str]:
        """
        获取网页内容
        
        Args:
            url: 目标URL
            
        Returns:
            网页内容或None
        """
        if not self.session:
            await self.initialize()
            
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    content = await response.text()
                    logger.debug(f"成功获取 {url}")
                    return content
                else:
                    logger.warning(f"获取 {url} 失败，状态码: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"获取 {url} 时出错: {e}")
            return None
    
    async def crawl(self) -> List[Dict]:
        """
        执行爬取操作
        子类必须实现此方法
        
        Returns:
            爬取结果列表
        """
        raise NotImplementedError("子类必须实现 crawl 方法")
    
    async def cleanup(self):
        """清理资源"""
        if self.session:
            await self.session.close()
            logger.info(f"爬虫 {self.name} 资源已清理")
    
    def save_results(self, filepath: str):
        """
        保存爬取结果
        
        Args:
            filepath: 保存路径
        """
        # 待实现：保存结果到文件
        pass
    
    def __del__(self):
        """析构函数，确保资源清理"""
        if self.session:
            asyncio.create_task(self.cleanup())