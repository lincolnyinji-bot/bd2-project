"""
数据排序器
负责按优先级排序清洗后的数据
"""

from typing import Dict, List
from loguru import logger


class DataSorter:
    """数据排序器"""
    
    def __init__(self, config: Dict):
        """
        初始化数据排序器
        
        Args:
            config: 排序配置
        """
        self.config = config
        
    def sort(self, cleaned_data: List[Dict]) -> List[Dict]:
        """
        排序清洗后的数据
        
        Args:
            cleaned_data: 清洗后的数据列表
            
        Returns:
            排序后的数据列表
        """
        logger.info(f"开始排序 {len(cleaned_data)} 条数据")
        
        if not cleaned_data:
            return []
        
        # 计算每个数据项的排序分数
        scored_data = []
        for item in cleaned_data:
            try:
                score = self._calculate_sort_score(item)
                item['sort_score'] = score
                scored_data.append(item)
            except Exception as e:
                logger.error(f"计算排序分数时出错: {e}, 数据: {item}")
        
        # 按分数降序排序
        sorted_data = sorted(scored_data, key=lambda x: x['sort_score'], reverse=True)
        
        logger.info(f"数据排序完成，最高分: {sorted_data[0]['sort_score'] if sorted_data else 0}")
        return sorted_data
    
    def _calculate_sort_score(self, item: Dict) -> float:
        """
        计算排序分数
        
        Args:
            item: 数据项
            
        Returns:
            排序分数
        """
        score = 0
        
        # 1. 地点优先级（最高40分）
        location_priority = item.get('location_priority', 0)
        score += location_priority * 10  # 深圳3*10=30, 上海2*10=20, 北京1*10=10
        
        # 2. 数据质量分数（最高30分）
        quality_score = item.get('quality_score', 0)
        score += quality_score * 0.3  # 转换为30分制
        
        # 3. 行业匹配度（最高20分）
        industry_match = self._calculate_industry_match(item)
        score += industry_match * 20
        
        # 4. 职位匹配度（最高10分）
        position_match = self._calculate_position_match(item)
        score += position_match * 10
        
        return score
    
    def _calculate_industry_match(self, item: Dict) -> float:
        """
        计算行业匹配度
        
        Args:
            item: 数据项
            
        Returns:
            行业匹配度（0-1）
        """
        target_industries = self.config.get('target_industries', [])
        if not target_industries:
            return 0.5  # 默认中等匹配度
        
        content = ''
        if 'content' in item:
            content += item['content']
        if 'title' in item:
            content += item['title']
        
        content_lower = content.lower()
        
        # 检查是否包含目标行业关键词
        match_count = 0
        for industry in target_industries:
            if industry.lower() in content_lower:
                match_count += 1
        
        # 计算匹配度
        if match_count > 0:
            return min(match_count / len(target_industries), 1.0)
        else:
            return 0
    
    def _calculate_position_match(self, item: Dict) -> float:
        """
        计算职位匹配度
        
        Args:
            item: 数据项
            
        Returns:
            职位匹配度（0-1）
        """
        target_positions = self.config.get('target_positions', [])
        if not target_positions:
            return 0.5  # 默认中等匹配度
        
        position = item.get('position', '').lower()
        if not position:
            return 0
        
        # 检查是否包含目标职位关键词
        for target_position in target_positions:
            if target_position.lower() in position:
                return 1.0
        
        return 0
    
    def group_by_location(self, sorted_data: List[Dict]) -> Dict[str, List[Dict]]:
        """
        按地点分组数据
        
        Args:
            sorted_data: 排序后的数据
            
        Returns:
            按地点分组的数据字典
        """
        grouped_data = {}
        
        for item in sorted_data:
            location = item.get('location', '未知地点')
            if location not in grouped_data:
                grouped_data[location] = []
            grouped_data[location].append(item)
        
        # 按地点优先级排序分组
        location_order = ['深圳', '上海', '北京']
        ordered_groups = {}
        
        for location in location_order:
            if location in grouped_data:
                ordered_groups[location] = grouped_data[location]
        
        # 添加其他地点
        for location, items in grouped_data.items():
            if location not in ordered_groups:
                ordered_groups[location] = items
        
        return ordered_groups
    
    def get_top_items(self, sorted_data: List[Dict], limit: int = 10) -> List[Dict]:
        """
        获取排名前N的数据项
        
        Args:
            sorted_data: 排序后的数据
            limit: 返回数量限制
            
        Returns:
            前N个数据项
        """
        return sorted_data[:limit]
    
    def generate_summary(self, sorted_data: List[Dict]) -> Dict:
        """
        生成数据摘要
        
        Args:
            sorted_data: 排序后的数据
            
        Returns:
            数据摘要字典
        """
        if not sorted_data:
            return {
                'total_count': 0,
                'location_distribution': {},
                'average_score': 0,
                'top_positions': []
            }
        
        # 统计地点分布
        location_distribution = {}
        for item in sorted_data:
            location = item.get('location', '未知地点')
            location_distribution[location] = location_distribution.get(location, 0) + 1
        
        # 统计职位分布
        position_distribution = {}
        for item in sorted_data:
            position = item.get('position', '未知职位')
            position_distribution[position] = position_distribution.get(position, 0) + 1
        
        # 计算平均分数
        total_score = sum(item.get('sort_score', 0) for item in sorted_data)
        average_score = total_score / len(sorted_data)
        
        # 获取热门职位
        top_positions = sorted(position_distribution.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_count': len(sorted_data),
            'location_distribution': location_distribution,
            'average_score': round(average_score, 2),
            'top_positions': top_positions,
            'date': '2026-03-25'
        }