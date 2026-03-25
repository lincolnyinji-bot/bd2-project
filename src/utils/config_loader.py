"""
配置加载器
负责加载和管理配置文件
"""

import yaml
import os
from typing import Dict, Any
from loguru import logger


class ConfigLoader:
    """配置加载器"""
    
    def __init__(self, config_dir: str = "config"):
        """
        初始化配置加载器
        
        Args:
            config_dir: 配置文件目录
        """
        self.config_dir = config_dir
        self.configs = {}
        
    def load_all_configs(self) -> Dict[str, Any]:
        """
        加载所有配置文件
        
        Returns:
            配置字典
        """
        try:
            # 确保配置目录存在
            if not os.path.exists(self.config_dir):
                logger.warning(f"配置目录不存在：{self.config_dir}")
                os.makedirs(self.config_dir, exist_ok=True)
            
            # 加载所有YAML配置文件
            config_files = [
                'channels.yaml',
                'email.yaml', 
                'settings.yaml'
            ]
            
            for config_file in config_files:
                config_path = os.path.join(self.config_dir, config_file)
                self._load_config_file(config_path)
            
            logger.info(f"加载 {len(self.configs)} 个配置文件")
            return self.configs
            
        except Exception as e:
            logger.error(f"加载配置文件失败：{e}")
            return {}
    
    def _load_config_file(self, config_path: str):
        """
        加载单个配置文件
        
        Args:
            config_path: 配置文件路径
        """
        try:
            if not os.path.exists(config_path):
                logger.warning(f"配置文件不存在：{config_path}")
                # 创建默认配置文件
                self._create_default_config(config_path)
                return
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
                
            # 提取配置文件名（不含扩展名）
            config_name = os.path.basename(config_path).replace('.yaml', '')
            self.configs[config_name] = config_data
            
            logger.debug(f"加载配置文件：{config_path}")
            
        except yaml.YAMLError as e:
            logger.error(f"解析YAML文件失败：{config_path}, 错误：{e}")
        except Exception as e:
            logger.error(f"加载配置文件失败：{config_path}, 错误：{e}")
    
    def _create_default_config(self, config_path: str):
        """
        创建默认配置文件
        
        Args:
            config_path: 配置文件路径
        """
        config_name = os.path.basename(config_path)
        
        default_configs = {
            'channels.yaml': {
                'location_priority': [
                    {'name': '深圳', 'priority': 3, 'keywords': ['深圳', 'SZ', 'Shenzhen']},
                    {'name': '上海', 'priority': 2, 'keywords': ['上海', 'SH', 'Shanghai']},
                    {'name': '北京', 'priority': 1, 'keywords': ['北京', 'BJ', 'Beijing']}
                ],
                'channel_keywords': ['猎头', '人力资源', '人才服务', '招聘服务']
            },
            'email.yaml': {
                'smtp_server': {
                    'host': '待补充',
                    'port': 587,
                    'use_tls': True
                },
                'sender': {
                    'email': '待补充',
                    'name': '王桢'
                }
            },
            'settings.yaml': {
                'system': {
                    'name': 'BD2猎头自动化系统',
                    'version': '1.0.0',
                    'environment': 'development'
                },
                'scheduler': {
                    'daily_execution_time': '09:00',
                    'timezone': 'Asia/Shanghai'
                }
            }
        }
        
        config_name_only = config_name.replace('.yaml', '')
        if config_name_only in default_configs:
            default_config = default_configs[config_name_only]
            
            # 确保目录存在
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            
            # 写入默认配置
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(default_config, f, default_flow_style=False, allow_unicode=True)
            
            logger.info(f"创建默认配置文件：{config_path}")
            
            # 加载新创建的配置文件
            self._load_config_file(config_path)
        else:
            logger.warning(f"未知的配置文件：{config_name}")
    
    def get_config(self, config_name: str, default: Any = None) -> Any:
        """
        获取指定配置
        
        Args:
            config_name: 配置名称
            default: 默认值
            
        Returns:
            配置值
        """
        return self.configs.get(config_name, default)
    
    def update_config(self, config_name: str, config_data: Dict):
        """
        更新配置
        
        Args:
            config_name: 配置名称
            config_data: 配置数据
        """
        try:
            config_path = os.path.join(self.config_dir, f"{config_name}.yaml")
            
            # 确保目录存在
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            
            # 写入配置
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, default_flow_style=False, allow_unicode=True)
            
            # 更新内存中的配置
            self.configs[config_name] = config_data
            
            logger.info(f"更新配置文件：{config_path}")
            
        except Exception as e:
            logger.error(f"更新配置文件失败：{e}")
    
    def reload_config(self, config_name: str = None):
        """
        重新加载配置
        
        Args:
            config_name: 配置名称（None表示重新加载所有配置）
        """
        if config_name:
            config_path = os.path.join(self.config_dir, f"{config_name}.yaml")
            self._load_config_file(config_path)
            logger.info(f"重新加载配置：{config_name}")
        else:
            self.configs.clear()
            self.load_all_configs()
            logger.info("重新加载所有配置")
    
    def validate_config(self, config_name: str) -> bool:
        """
        验证配置是否有效
        
        Args:
            config_name: 配置名称
            
        Returns:
            配置是否有效
        """
        config = self.get_config(config_name)
        if not config:
            logger.warning(f"配置不存在：{config_name}")
            return False
        
        # 根据配置类型进行验证
        if config_name == 'channels':
            required_fields = ['location_priority', 'channel_keywords']
            for field in required_fields:
                if field not in config:
                    logger.error(f"配置验证失败：{config_name} 缺少字段 {field}")
                    return False
        
        elif config_name == 'email':
            required_fields = ['smtp_server', 'sender']
            for field in required_fields:
                if field not in config:
                    logger.error(f"配置验证失败：{config_name} 缺少字段 {field}")
                    return False
            
            # 验证SMTP配置
            smtp_config = config['smtp_server']
            if not smtp_config.get('host') or smtp_config.get('host') == '待补充':
                logger.warning("SMTP服务器地址未配置")
        
        elif config_name == 'settings':
            required_fields = ['system', 'scheduler']
            for field in required_fields:
                if field not in config:
                    logger.error(f"配置验证失败：{config_name} 缺少字段 {field}")
                    return False
        
        logger.debug(f"配置验证通过：{config_name}")
        return True
    
    def get_config_summary(self) -> Dict:
        """
        获取配置摘要
        
        Returns:
            配置摘要信息
        """
        summary = {
            'total_configs': len(self.configs),
            'config_names': list(self.configs.keys()),
            'validation_results': {}
        }
        
        for config_name in self.configs:
            is_valid = self.validate_config(config_name)
            summary['validation_results'][config_name] = is_valid
        
        return summary