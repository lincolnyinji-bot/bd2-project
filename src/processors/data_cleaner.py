"""
数据清洗器
负责清洗和标准化爬取的数据
"""

from typing import Dict, List
from loguru import logger


class DataCleaner:
    """数据清洗器"""
    
    def __init__(self, config: Dict):
        """
        初始化数据清洗器
        
        Args:
            config: 清洗配置
        """
        self.config = config
        self.channel_keywords = config.get('channel_keywords', [])
        self.location_priority = config.get('location_priority', [])
        
    def clean(self, raw_data: List[Dict]) -> List[Dict]:
        """
        清洗原始数据
        
        Args:
            raw_data: 原始数据列表
            
        Returns:
            清洗后的数据列表
        """
        logger.info(f"开始清洗 {len(raw_data)} 条原始数据")
        
        cleaned_data = []
        for item in raw_data:
            try:
                cleaned_item = self._clean_item(item)
                if cleaned_item:
                    cleaned_data.append(cleaned_item)
            except Exception as e:
                logger.error(f"清洗数据项时出错: {e}, 数据: {item}")
        
        logger.info(f"数据清洗完成，保留 {len(cleaned_data)} 条有效数据")
        return cleaned_data
    
    def _clean_item(self, item: Dict) -> Dict:
        """
        清洗单个数据项
        
        Args:
            item: 原始数据项
            
        Returns:
            清洗后的数据项或None
        """
        # 1. 检查是否为渠道方（猎头公司）
        if self._is_channel(item):
            logger.debug(f"过滤渠道方数据: {item.get('company', '未知公司')}")
            return None
        
        # 2. 标准化字段
        cleaned_item = item.copy()
        
        # 标准化公司名称
        if 'company' in cleaned_item:
            cleaned_item['company'] = self._standardize_company_name(cleaned_item['company'])
        
        # 标准化职位名称
        if 'position' in cleaned_item:
            cleaned_item['position'] = self._standardize_position_name(cleaned_item['position'])
        
        # 标准化地点
        if 'location' in cleaned_item:
            cleaned_item['location'] = self._standardize_location(cleaned_item['location'])
            cleaned_item['location_priority'] = self._get_location_priority(cleaned_item['location'])
        
        # 提取联系人信息
        cleaned_item['contact_info'] = self._extract_contact_info(item)
        
        # 计算数据质量分数
        cleaned_item['quality_score'] = self._calculate_quality_score(cleaned_item)
        
        # 添加处理时间戳
        cleaned_item['processed_at'] = '2026-03-25 09:00:00'  # 待替换为实际时间
        
        return cleaned_item
    
    def _is_channel(self, item: Dict) -> bool:
        """
        判断是否为渠道方（猎头公司）
        
        Args:
            item: 数据项
            
        Returns:
            是否为渠道方
        """
        content = ''
        if 'content' in item:
            content += item['content']
        if 'title' in item:
            content += item['title']
        if 'company' in item:
            content += item['company']
        
        content_lower = content.lower()
        
        # 检查是否包含渠道方关键词
        for keyword in self.channel_keywords:
            if keyword in content_lower:
                return True
        
        return False
    
    def _standardize_company_name(self, company: str) -> str:
        """
        标准化公司名称
        
        Args:
            company: 原始公司名称
            
        Returns:
            标准化后的公司名称
        """
        if not company:
            return '未知公司'
        
        # 去除多余空格和特殊字符
        company = company.strip()
        
        # 去除常见前缀后缀
        prefixes = ['某', '知名', '领先', '顶级', '著名']
        for prefix in prefixes:
            if company.startswith(prefix):
                company = company[len(prefix):]
        
        return company
    
    def _standardize_position_name(self, position: str) -> str:
        """
        标准化职位名称
        
        Args:
            position: 原始职位名称
            
        Returns:
            标准化后的职位名称
        """
        if not position:
            return '未知职位'
        
        position = position.strip()
        
        # 职位名称映射
        position_mapping = {
            '投资经理': '投资经理',
            '投资总监': '投资总监',
            '分析师': '行业分析师',
            '研究员': '行业研究员',
            '合伙人': '合伙人',
            'vp': '副总裁',
            'associate': '投资助理',
            'analyst': '分析师'
        }
        
        for key, value in position_mapping.items():
            if key in position.lower():
                return value
        
        return position
    
    def _standardize_location(self, location: str) -> str:
        """
        标准化地点
        
        Args:
            location: 原始地点
            
        Returns:
            标准化后的地点
        """
        if not location:
            return '未知地点'
        
        location = location.strip()
        
        # 地点映射
        location_mapping = {
            '深圳': '深圳',
            'shenzhen': '深圳',
            'sz': '深圳',
            '上海': '上海',
            'shanghai': '上海',
            'sh': '上海',
            '北京': '北京',
            'beijing': '北京',
            'bj': '北京'
        }
        
        for key, value in location_mapping.items():
            if key.lower() in location.lower():
                return value
        
        return location
    
    def _get_location_priority(self, location: str) -> int:
        """
        获取地点优先级
        
        Args:
            location: 地点
            
        Returns:
            优先级分数
        """
        for loc_info in self.location_priority:
            if location in loc_info.get('keywords', []):
                return loc_info.get('priority', 0)
        
        return 0
    
    def _extract_contact_info(self, item: Dict) -> Dict:
        """
        提取联系人信息
        
        Args:
            item: 数据项
            
        Returns:
            联系人信息字典
        """
        contact_info = {
            'email': '',
            'phone': '',
            'contact_person': '',
            'wechat': ''
        }
        
        # 待实现：从内容中提取联系人信息
        # 这里返回空信息，实际使用时需要实现提取逻辑
        
        return contact_info
    
    def _calculate_quality_score(self, item: Dict) -> float:
        """
        计算数据质量分数
        
        Args:
            item: 数据项
            
        Returns:
            质量分数（0-100）
        """
        score = 0
        
        # 1. 公司名称完整性（20分）
        if item.get('company') and item['company'] != '未知公司':
            score += 20
        
        # 2. 职位名称完整性（20分）
        if item.get('position') and item['position'] != '未知职位':
            score += 20
        
        # 3. 地点完整性（20分）
        if item.get('location') and item['location'] != '未知地点':
            score += 20
        
        # 4. 内容完整性（20分）
        if item.get('content') and len(item['content']) > 50:
            score += 20
        
        # 5. 发布时间（20分）
        if item.get('publish_date'):
            score += 20
        
        return min(score, 100)