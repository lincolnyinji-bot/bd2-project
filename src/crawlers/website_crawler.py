"""
投资机构官网爬虫
负责从投资机构官网采集招聘信息
"""

from typing import Dict, List
from .base_crawler import BaseCrawler
from loguru import logger


class WebsiteCrawler(BaseCrawler):
    """投资机构官网爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__("投资机构官网爬虫", config)
        self.websites = config.get('investment_websites', [])
        
    async def crawl(self) -> List[Dict]:
        """
        爬取投资机构官网
        
        Returns:
            招聘信息列表
        """
        logger.info(f"开始爬取 {len(self.websites)} 个投资机构官网")
        
        results = []
        for website in self.websites:
            if not website.get('active', True):
                continue
                
            try:
                website_results = await self._crawl_website(website)
                results.extend(website_results)
                logger.info(f"官网 {website['name']} 爬取完成，找到 {len(website_results)} 条信息")
            except Exception as e:
                logger.error(f"爬取官网 {website['name']} 时出错: {e}")
        
        self.results = results
        logger.info(f"投资机构官网爬取完成，总计 {len(results)} 条信息")
        return results
    
    async def _crawl_website(self, website: Dict) -> List[Dict]:
        """
        爬取单个投资机构官网
        
        Args:
            website: 网站配置
            
        Returns:
            该网站的招聘信息
        """
        url = website.get('url', '')
        if not url:
            logger.warning(f"网站 {website['name']} 没有配置URL")
            return []
        
        try:
            # 获取网页内容
            content = await self.fetch(url)
            if not content:
                return []
            
            # 解析招聘信息
            recruitment_info = self._parse_recruitment_page(content, website)
            
            return recruitment_info
            
        except Exception as e:
            logger.error(f"爬取网站 {website['name']} 时出错: {e}")
            return []
    
    def _parse_recruitment_page(self, content: str, website: Dict) -> List[Dict]:
        """
        解析招聘页面内容
        
        Args:
            content: 网页内容
            website: 网站配置
            
        Returns:
            解析出的招聘信息
        """
        # 待实现：具体的网页解析逻辑
        # 这里返回模拟数据
        
        # 模拟数据
        mock_data = [
            {
                'source': '投资机构官网',
                'website': website['name'],
                'title': f'{website["name"]}招聘医疗健康投资经理',
                'content': f'{website["name"]}正在招聘医疗健康领域的投资经理，要求有相关行业经验...',
                'location': '北京',
                'company': website['name'],
                'position': '投资经理',
                'publish_date': '2026-03-25',
                'url': website.get('url', ''),
                'category': website.get('category', '')
            }
        ]
        
        # 根据网站类型添加更多模拟数据
        if website.get('category') == 'VC':
            mock_data.append({
                'source': '投资机构官网',
                'website': website['name'],
                'title': f'{website["name"]}招聘生物医药分析师',
                'content': f'{website["name"]}招聘生物医药行业分析师，要求硕士以上学历...',
                'location': '上海',
                'company': website['name'],
                'position': '行业分析师',
                'publish_date': '2026-03-24',
                'url': website.get('url', ''),
                'category': website.get('category', '')
            })
        
        return mock_data
    
    def _find_career_page(self, content: str) -> str:
        """
        在网站内容中查找招聘/职业页面链接
        
        Args:
            content: 网页内容
            
        Returns:
            招聘页面URL
        """
        # 待实现：查找招聘页面链接的逻辑
        career_keywords = [
            'career', 'careers', 'job', 'jobs', 'recruitment',
            '招聘', '招贤纳士', '加入我们', '人才招聘', '职位'
        ]
        
        # 简单的链接查找逻辑
        import re
        
        # 查找包含关键词的链接
        links = re.findall(r'href="([^"]*)"', content)
        
        for link in links:
            for keyword in career_keywords:
                if keyword.lower() in link.lower():
                    return link
        
        return ''