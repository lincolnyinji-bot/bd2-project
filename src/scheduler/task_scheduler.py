"""
任务调度器
负责任务的定时调度和执行
"""

import asyncio
from datetime import datetime, time
from typing import Dict, Callable
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from loguru import logger


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, config: Dict):
        """
        初始化任务调度器
        
        Args:
            config: 调度配置
        """
        self.config = config
        self.scheduler = AsyncIOScheduler()
        self.tasks = {}
        
    def add_daily_task(self, task_func: Callable, task_name: str, execution_time: str = "09:00"):
        """
        添加每日任务
        
        Args:
            task_func: 任务函数
            task_name: 任务名称
            execution_time: 执行时间（格式：HH:MM）
        """
        try:
            # 解析执行时间
            hour, minute = map(int, execution_time.split(':'))
            
            # 创建cron触发器
            trigger = CronTrigger(hour=hour, minute=minute)
            
            # 添加任务
            job = self.scheduler.add_job(
                task_func,
                trigger=trigger,
                id=task_name,
                name=task_name,
                replace_existing=True
            )
            
            self.tasks[task_name] = job
            logger.info(f"添加每日任务：{task_name}，执行时间：{execution_time}")
            
        except Exception as e:
            logger.error(f"添加每日任务失败：{e}")
    
    def add_interval_task(self, task_func: Callable, task_name: str, interval_minutes: int):
        """
        添加间隔任务
        
        Args:
            task_func: 任务函数
            task_name: 任务名称
            interval_minutes: 间隔分钟数
        """
        try:
            # 添加任务
            job = self.scheduler.add_job(
                task_func,
                'interval',
                minutes=interval_minutes,
                id=task_name,
                name=task_name,
                replace_existing=True
            )
            
            self.tasks[task_name] = job
            logger.info(f"添加间隔任务：{task_name}，间隔：{interval_minutes}分钟")
            
        except Exception as e:
            logger.error(f"添加间隔任务失败：{e}")
    
    def add_one_time_task(self, task_func: Callable, task_name: str, run_date: datetime):
        """
        添加一次性任务
        
        Args:
            task_func: 任务函数
            task_name: 任务名称
            run_date: 运行时间
        """
        try:
            # 添加任务
            job = self.scheduler.add_job(
                task_func,
                'date',
                run_date=run_date,
                id=task_name,
                name=task_name,
                replace_existing=True
            )
            
            self.tasks[task_name] = job
            logger.info(f"添加一次性任务：{task_name}，运行时间：{run_date}")
            
        except Exception as e:
            logger.error(f"添加一次性任务失败：{e}")
    
    def remove_task(self, task_name: str):
        """
        移除任务
        
        Args:
            task_name: 任务名称
        """
        if task_name in self.tasks:
            self.tasks[task_name].remove()
            del self.tasks[task_name]
            logger.info(f"移除任务：{task_name}")
    
    def start(self):
        """启动调度器"""
        try:
            self.scheduler.start()
            logger.info("任务调度器已启动")
            
            # 打印任务列表
            self.print_task_list()
            
        except Exception as e:
            logger.error(f"启动调度器失败：{e}")
    
    def stop(self):
        """停止调度器"""
        try:
            self.scheduler.shutdown()
            logger.info("任务调度器已停止")
            
        except Exception as e:
            logger.error(f"停止调度器失败：{e}")
    
    def print_task_list(self):
        """打印任务列表"""
        jobs = self.scheduler.get_jobs()
        
        if not jobs:
            logger.info("当前没有调度任务")
            return
        
        logger.info("=== 当前调度任务列表 ===")
        for job in jobs:
            next_run = job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else '无'
            logger.info(f"任务：{job.name}")
            logger.info(f"  ID：{job.id}")
            logger.info(f"  下次执行：{next_run}")
            logger.info(f"  触发器：{job.trigger}")
            logger.info("---")
    
    async def run_immediately(self, task_name: str):
        """
        立即运行任务
        
        Args:
            task_name: 任务名称
        """
        if task_name in self.tasks:
            try:
                logger.info(f"立即运行任务：{task_name}")
                job = self.tasks[task_name]
                await job.func()
                
            except Exception as e:
                logger.error(f"立即运行任务失败：{e}")
        else:
            logger.warning(f"任务不存在：{task_name}")
    
    def get_task_status(self, task_name: str) -> Dict:
        """
        获取任务状态
        
        Args:
            task_name: 任务名称
            
        Returns:
            任务状态信息
        """
        if task_name not in self.tasks:
            return {'exists': False}
        
        job = self.tasks[task_name]
        
        status = {
            'exists': True,
            'name': job.name,
            'id': job.id,
            'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
            'trigger': str(job.trigger),
            'pending': job.pending
        }
        
        return status
    
    def pause_task(self, task_name: str):
        """
        暂停任务
        
        Args:
            task_name: 任务名称
        """
        if task_name in self.tasks:
            self.tasks[task_name].pause()
            logger.info(f"暂停任务：{task_name}")
    
    def resume_task(self, task_name: str):
        """
        恢复任务
        
        Args:
            task_name: 任务名称
        """
        if task_name in self.tasks:
            self.tasks[task_name].resume()
            logger.info(f"恢复任务：{task_name}")
    
    def modify_task_schedule(self, task_name: str, new_schedule: Dict):
        """
        修改任务调度时间
        
        Args:
            task_name: 任务名称
            new_schedule: 新的调度配置
        """
        if task_name not in self.tasks:
            logger.warning(f"任务不存在：{task_name}")
            return
        
        try:
            job = self.tasks[task_name]
            
            # 根据调度类型修改触发器
            schedule_type = new_schedule.get('type', 'daily')
            
            if schedule_type == 'daily':
                execution_time = new_schedule.get('execution_time', '09:00')
                hour, minute = map(int, execution_time.split(':'))
                new_trigger = CronTrigger(hour=hour, minute=minute)
                
            elif schedule_type == 'interval':
                interval_minutes = new_schedule.get('interval_minutes', 60)
                new_trigger = 'interval'
                job.reschedule(trigger=new_trigger, minutes=interval_minutes)
                return
                
            elif schedule_type == 'cron':
                cron_expr = new_schedule.get('cron_expression', '0 9 * * *')
                new_trigger = CronTrigger.from_crontab(cron_expr)
            
            else:
                logger.error(f"不支持的调度类型：{schedule_type}")
                return
            
            # 重新调度任务
            job.reschedule(trigger=new_trigger)
            logger.info(f"修改任务调度：{task_name}，新调度：{new_schedule}")
            
        except Exception as e:
            logger.error(f"修改任务调度失败：{e}")