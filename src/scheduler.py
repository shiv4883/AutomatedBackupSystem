#!/usr/bin/env python3
"""
Enhanced Scheduler Module for Screenshot Backup Tool
Provides advanced scheduling and monitoring capabilities
"""

import time
import threading
from datetime import datetime, timedelta
from typing import Callable, Optional
import logging

class BackupScheduler:
    """Advanced scheduler for backup operations"""
    
    def __init__(self, callback: Callable, logger: Optional[logging.Logger] = None):
        self.callback = callback
        self.logger = logger or logging.getLogger(__name__)
        
        # Scheduler state
        self.is_running = False
        self.scheduler_thread = None
        
        # Schedule settings
        self.interval_minutes = 5
        self.max_consecutive_failures = 3
        self.consecutive_failures = 0
        self.last_run_time = None
        self.last_success_time = None
        
        # Statistics
        self.total_runs = 0
        self.successful_runs = 0
        self.failed_runs = 0
    
    def start(self, interval_minutes: int = 5):
        """Start the scheduler"""
        if self.is_running:
            return False
        
        self.interval_minutes = interval_minutes
        self.is_running = True
        self.consecutive_failures = 0
        
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        
        self.logger.info(f"Backup scheduler started (interval: {interval_minutes} minutes)")
        return True
    
    def stop(self):
        """Stop the scheduler"""
        if not self.is_running:
            return False
        
        self.is_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=1)
        
        self.logger.info("Backup scheduler stopped")
        return True
    
    def _scheduler_loop(self):
        """Main scheduler loop"""
        while self.is_running:
            try:
                # Wait for the specified interval
                for _ in range(self.interval_minutes * 60):
                    if not self.is_running:
                        return
                    time.sleep(1)
                
                if self.is_running:
                    self._execute_backup()
                    
            except Exception as e:
                self.logger.warning(f"Could not create log file handler: {e}")
    
    def get_logger(self):
        """Get the configured logger"""
        return self.logger


class BackupStats:
    """Track backup statistics and performance"""
    
    def __init__(self):
        self.reset_stats()
    
    def reset_stats(self):
        """Reset all statistics"""
        self.total_files_processed = 0
        self.total_files_backed_up = 0
        self.total_files_failed = 0
        self.total_bytes_processed = 0
        self.backup_sessions = 0
        self.start_time = datetime.now()
        self.last_backup_time = None
        self.average_file_size = 0
        self.largest_file_size = 0
        self.file_type_stats = {}
    
    def add_file_stat(self, file_path: str, size_bytes: int, success: bool):
        """Add statistics for a processed file"""
        self.total_files_processed += 1
        self.total_bytes_processed += size_bytes
        
        if success:
            self.total_files_backed_up += 1
        else:
            self.total_files_failed += 1
        
        # Update file size stats
        if size_bytes > self.largest_file_size:
            self.largest_file_size = size_bytes
        
        if self.total_files_processed > 0:
            self.average_file_size = self.total_bytes_processed / self.total_files_processed
        
        # Track file types
        import os
        file_ext = os.path.splitext(file_path)[1].lower()
        self.file_type_stats[file_ext] = self.file_type_stats.get(file_ext, 0) + 1
    
    def start_backup_session(self):
        """Mark the start of a backup session"""
        self.backup_sessions += 1
        self.last_backup_time = datetime.now()
    
    def get_summary(self):
        """Get summary statistics"""
        runtime = datetime.now() - self.start_time
        success_rate = (self.total_files_backed_up / max(1, self.total_files_processed)) * 100
        
        return {
            'total_files_processed': self.total_files_processed,
            'total_files_backed_up': self.total_files_backed_up,
            'total_files_failed': self.total_files_failed,
            'success_rate': round(success_rate, 1),
            'total_bytes_processed': self.total_bytes_processed,
            'average_file_size': round(self.average_file_size),
            'largest_file_size': self.largest_file_size,
            'backup_sessions': self.backup_sessions,
            'runtime_hours': round(runtime.total_seconds() / 3600, 2),
            'last_backup_time': self.last_backup_time,
            'file_type_stats': self.file_type_stats
        }
    
    def format_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"


# Example usage and integration helper
class EnhancedBackupManager:
    """Manager class that integrates all enhanced features"""
    
    def __init__(self, source_path: str, backup_path: str, log_file: str = None):
        self.source_path = source_path
        self.backup_path = backup_path
        
        # Initialize components
        self.logger_manager = BackupLogger(log_file)
        self.logger = self.logger_manager.get_logger()
        self.stats = BackupStats()
        self.scheduler = BackupScheduler(self._perform_backup, self.logger)
        
        # Screenshot patterns
        self.screenshot_patterns = [
            r'Screenshot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
            r'Screen Shot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
            r'CleanShot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
            r'.*screenshot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
        ]
    
    def _perform_backup(self) -> bool:
        """Perform backup operation (to be called by scheduler)"""
        try:
            self.stats.start_backup_session()
            # This would integrate with your main backup logic
            # Return True for success, False for failure
            return True
        except Exception as e:
            self.logger.error(f"Backup operation failed: {e}")
            return False
    
    def start_auto_backup(self, interval_minutes: int = 5):
        """Start automatic backup"""
        return self.scheduler.start(interval_minutes)
    
    def stop_auto_backup(self):
        """Stop automatic backup"""
        return self.scheduler.stop()
    
    def get_scheduler_stats(self):
        """Get scheduler statistics"""
        return self.scheduler.get_stats()
    
    def get_backup_stats(self):
        """Get backup statistics"""
        return self.stats.get_summary()
    
    def reset_stats(self):
        """Reset all statistics"""
        self.stats.reset_stats()


# Configuration manager
class ConfigManager:
    """Manage configuration settings"""
    
    def __init__(self, config_file: str = None):
        self.config_file = config_file
        self.settings = self._load_default_settings()
        
        if config_file:
            self.load_config()
    
    def _load_default_settings(self):
        """Load default configuration settings"""
        from pathlib import Path
        return {
            'source_folder': str(Path.home() / "Desktop"),
            'backup_folder': str(Path.home() / "Documents" / "screenshots"),
            'organize_by_date': True,
            'delete_after_backup': False,
            'auto_backup_interval': 300,  # seconds
            'max_consecutive_failures': 3,
            'log_level': 'INFO',
            'screenshot_patterns': [
                r'Screenshot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
                r'Screen Shot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
                r'CleanShot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self,
                r'.*screenshot.*\.png.logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self
            ]
        }
    
    def load_config(self):
        """Load configuration from file"""
        if not self.config_file:
            return
        
        try:
            import json
            from pathlib import Path
            
            config_path = Path(self.config_file)
            if config_path.exists():
                with open(config_path, 'r') as f:
                    file_settings = json.load(f)
                    self.settings.update(file_settings)
        except Exception as e:
            logging.warning(f"Could not load config file: {e}")
    
    def save_config(self):
        """Save current configuration to file"""
        if not self.config_file:
            return False
        
        try:
            import json
            from pathlib import Path
            
            config_path = Path(self.config_file)
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(config_path, 'w') as f:
                json.dump(self.settings, f, indent=2)
            return True
        except Exception as e:
            logging.error(f"Could not save config file: {e}")
            return False
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.settings.get(key, default)
    
    def set(self, key: str, value):
        """Set configuration value"""
        self.settings[key] = value
    
    def update(self, new_settings: dict):
        """Update multiple settings"""
        self.settings.update(new_settings).logger.error(f"Scheduler loop error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def _execute_backup(self):
        """Execute the backup callback"""
        self.total_runs += 1
        self.last_run_time = datetime.now()
        
        try:
            # Execute the backup
            success = self.callback()
            
            if success:
                self.successful_runs += 1
                self.consecutive_failures = 0
                self.last_success_time = datetime.now()
                self.logger.info("Scheduled backup completed successfully")
            else:
                self.failed_runs += 1
                self.consecutive_failures += 1
                self.logger.warning(f"Scheduled backup failed (attempt {self.consecutive_failures})")
                
        except Exception as e:
            self.failed_runs += 1
            self.consecutive_failures += 1
            self.logger.error(f"Scheduled backup error: {e}")
        
        # Check for consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            self.logger.error(f"Too many consecutive failures ({self.consecutive_failures}). Stopping scheduler.")
            self.stop()
    
    def get_stats(self):
        """Get scheduler statistics"""
        return {
            'is_running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'total_runs': self.total_runs,
            'successful_runs': self.successful_runs,
            'failed_runs': self.failed_runs,
            'consecutive_failures': self.consecutive_failures,
            'last_run_time': self.last_run_time,
            'last_success_time': self.last_success_time,
            'success_rate': (self.successful_runs / max(1, self.total_runs)) * 100
        }
    
    def get_next_run_time(self):
        """Get the estimated next run time"""
        if not self.is_running or not self.last_run_time:
            return None
        
        return self.last_run_time + timedelta(minutes=self.interval_minutes)


class FileWatcher:
    """Monitor directory for new screenshot files"""
    
    def __init__(self, watch_path: str, callback: Callable, patterns: list):
        self.watch_path = watch_path
        self.callback = callback
        self.patterns = patterns
        self.is_watching = False
        self.watcher_thread = None
        self.known_files = set()
        
        # Initialize known files
        self._update_known_files()
    
    def start(self):
        """Start watching for file changes"""
        if self.is_watching:
            return False
        
        self.is_watching = True
        self.watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self.watcher_thread.start()
        return True
    
    def stop(self):
        """Stop watching for file changes"""
        if not self.is_watching:
            return False
        
        self.is_watching = False
        if self.watcher_thread:
            self.watcher_thread.join(timeout=1)
        return True
    
    def _watch_loop(self):
        """Main watching loop"""
        while self.is_watching:
            try:
                current_files = self._get_screenshot_files()
                new_files = current_files - self.known_files
                
                if new_files:
                    self.callback(list(new_files))
                    self.known_files = current_files
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"File watcher error: {e}")
                time.sleep(5)
    
    def _get_screenshot_files(self):
        """Get current screenshot files"""
        import os
        import re
        from pathlib import Path
        
        files = set()
        try:
            watch_dir = Path(self.watch_path)
            if watch_dir.exists():
                for file_path in watch_dir.iterdir():
                    if file_path.is_file():
                        for pattern in self.patterns:
                            if re.match(pattern, file_path.name, re.IGNORECASE):
                                files.add(str(file_path))
                                break
        except Exception:
            pass
        
        return files
    
    def _update_known_files(self):
        """Update the set of known files"""
        self.known_files = self._get_screenshot_files()


class BackupLogger:
    """Enhanced logging for backup operations"""
    
    def __init__(self, log_file: str = None):
        self.logger = logging.getLogger('screenshot_backup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            try:
                from pathlib import Path
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(logging.DEBUG)
                file_format = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_format)
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                self