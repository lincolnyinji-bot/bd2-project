"""
邮件发送器
负责发送邮件和跟踪发送状态
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional
from loguru import logger


class EmailSender:
    """邮件发送器"""
    
    def __init__(self, config: Dict):
        """
        初始化邮件发送器
        
        Args:
            config: 邮件配置
        """
        self.config = config
        self.smtp_config = config.get('smtp_server', {})
        self.sender_config = config.get('sender', {})
        self.sending_config = config.get('sending_config', {})
        
        # 测试模式
        self.test_mode = self.sending_config.get('test_mode', True)
        
    def send_email(self, recipient: Dict, template_type: str = 'general') -> Dict:
        """
        发送单封邮件
        
        Args:
            recipient: 收件人信息
            template_type: 模板类型
            
        Returns:
            发送结果
        """
        try:
            # 1. 准备邮件内容
            email_content = self._prepare_email(recipient, template_type)
            
            # 2. 测试模式检查
            if self.test_mode:
                logger.info(f"测试模式：准备发送邮件给 {recipient.get('email', '未知邮箱')}")
                return {
                    'success': True,
                    'recipient': recipient.get('email'),
                    'test_mode': True,
                    'message': '测试模式，未实际发送'
                }
            
            # 3. 实际发送邮件
            result = self._send_smtp_email(email_content)
            
            logger.info(f"邮件发送成功：{recipient.get('email')}")
            return result
            
        except Exception as e:
            logger.error(f"发送邮件失败：{e}")
            return {
                'success': False,
                'recipient': recipient.get('email'),
                'error': str(e)
            }
    
    def send_batch_emails(self, recipients: List[Dict], template_type: str = 'general') -> List[Dict]:
        """
        批量发送邮件
        
        Args:
            recipients: 收件人列表
            template_type: 模板类型
            
        Returns:
            发送结果列表
        """
        logger.info(f"开始批量发送邮件，收件人数量：{len(recipients)}")
        
        results = []
        batch_size = self.sending_config.get('batch_size', 10)
        
        for i in range(0, len(recipients), batch_size):
            batch = recipients[i:i + batch_size]
            logger.info(f"发送第 {i//batch_size + 1} 批，数量：{len(batch)}")
            
            for recipient in batch:
                try:
                    result = self.send_email(recipient, template_type)
                    results.append(result)
                    
                    # 记录发送状态
                    if result.get('success'):
                        logger.debug(f"邮件发送成功：{recipient.get('email')}")
                    else:
                        logger.warning(f"邮件发送失败：{recipient.get('email')} - {result.get('error')}")
                        
                except Exception as e:
                    logger.error(f"发送邮件时出错：{e}")
                    results.append({
                        'success': False,
                        'recipient': recipient.get('email'),
                        'error': str(e)
                    })
            
            # 批次间隔
            if i + batch_size < len(recipients):
                import time
                delay = self.sending_config.get('delay_between_batches', 60)
                logger.info(f"等待 {delay} 秒后发送下一批...")
                time.sleep(delay)
        
        # 统计发送结果
        success_count = sum(1 for r in results if r.get('success'))
        logger.info(f"批量发送完成，成功：{success_count}/{len(recipients)}")
        
        return results
    
    def _prepare_email(self, recipient: Dict, template_type: str) -> Dict:
        """
        准备邮件内容
        
        Args:
            recipient: 收件人信息
            template_type: 模板类型
            
        Returns:
            邮件内容字典
        """
        # 获取模板
        templates = self.config.get('templates', {})
        template = templates.get(template_type, templates.get('general', {}))
        
        # 获取模板变量
        template_vars = self.config.get('template_variables', {})
        
        # 构建邮件主题和正文
        subject = template.get('subject', '人才合作机会探讨')
        body_template = template.get('body', '')
        
        # 替换模板变量
        body = body_template.format(
            contact_name=recipient.get('contact_name', '负责人'),
            company_name=template_vars.get('company_name', ''),
            your_name=template_vars.get('your_name', ''),
            position=recipient.get('position', '相关职位'),
            industry=template_vars.get('industry', ''),
            contact_info=template_vars.get('contact_info', '')
        )
        
        # 构建邮件对象
        email_content = {
            'subject': subject,
            'body': body,
            'recipient_email': recipient.get('email', ''),
            'recipient_name': recipient.get('contact_name', ''),
            'sender_email': self.sender_config.get('email', ''),
            'sender_name': self.sender_config.get('name', '')
        }
        
        return email_content
    
    def _send_smtp_email(self, email_content: Dict) -> Dict:
        """
        通过SMTP发送邮件
        
        Args:
            email_content: 邮件内容
            
        Returns:
            发送结果
        """
        try:
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = f"{email_content['sender_name']} <{email_content['sender_email']}>"
            msg['To'] = f"{email_content['recipient_name']} <{email_content['recipient_email']}>"
            msg['Subject'] = email_content['subject']
            
            # 添加正文
            msg.attach(MIMEText(email_content['body'], 'plain', 'utf-8'))
            
            # 连接SMTP服务器
            smtp_host = self.smtp_config.get('host', '')
            smtp_port = self.smtp_config.get('port', 587)
            use_tls = self.smtp_config.get('use_tls', True)
            
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.ehlo()
                
                if use_tls:
                    server.starttls()
                    server.ehlo()
                
                # 登录
                sender_email = self.sender_config.get('email', '')
                sender_password = self.sender_config.get('password', '')
                server.login(sender_email, sender_password)
                
                # 发送邮件
                server.send_message(msg)
            
            return {
                'success': True,
                'recipient': email_content['recipient_email'],
                'message_id': '待实现消息ID',
                'sent_at': '2026-03-25 09:00:00'
            }
            
        except Exception as e:
            logger.error(f"SMTP发送失败：{e}")
            raise
    
    def check_blacklist(self, email: str) -> bool:
        """
        检查邮箱是否在黑名单中
        
        Args:
            email: 邮箱地址
            
        Returns:
            是否在黑名单中
        """
        blacklist = self.config.get('blacklist', {})
        blacklist_domains = blacklist.get('domains', [])
        blacklist_emails = blacklist.get('emails', [])
        
        # 检查完整邮箱
        if email in blacklist_emails:
            return True
        
        # 检查域名
        domain = email.split('@')[-1] if '@' in email else ''
        if domain in blacklist_domains:
            return True
        
        return False
    
    def generate_statistics(self, send_results: List[Dict]) -> Dict:
        """
        生成发送统计
        
        Args:
            send_results: 发送结果列表
            
        Returns:
            统计信息
        """
        total = len(send_results)
        success_count = sum(1 for r in send_results if r.get('success'))
        failure_count = total - success_count
        
        # 按模板类型统计
        template_stats = {}
        for result in send_results:
            template = result.get('template_type', 'general')
            template_stats[template] = template_stats.get(template, 0) + 1
        
        return {
            'total_sent': total,
            'success_count': success_count,
            'failure_count': failure_count,
            'success_rate': round(success_count / total * 100, 2) if total > 0 else 0,
            'template_stats': template_stats,
            'date': '2026-03-25'
        }