"""
Week 7: 并发安全模块（简化版）

由于系统是 asyncio 单线程模型，真正的并发风险有限。
这里提供轻量级的 threading.Lock 作为会话锁，防止多线程同时操作。

改进: 避免 fcntl 的 POSIX 限制和文件锁死问题
"""

import threading
from typing import Optional, Dict


class SessionLock:
    """简化的会话锁 - 基于 threading.Lock"""

    def __init__(self):
        self._locks: Dict[str, threading.Lock] = {}
        self._global_lock = threading.Lock()  # 保护 _locks 字典

    def get_lock(self, session_id: str) -> threading.Lock:
        """获取会话锁（线程安全）"""
        with self._global_lock:
            if session_id not in self._locks:
                self._locks[session_id] = threading.Lock()
            return self._locks[session_id]

    def release_lock(self, session_id: str):
        """释放会话锁（从管理器移除）"""
        with self._global_lock:
            if session_id in self._locks:
                del self._locks[session_id]

    def cleanup(self):
        """清理所有锁"""
        with self._global_lock:
            self._locks.clear()


# 全局锁管理器（单例）
_default_lock_manager: Optional[SessionLock] = None


def get_lock_manager() -> SessionLock:
    """获取默认锁管理器"""
    global _default_lock_manager
    if _default_lock_manager is None:
        _default_lock_manager = SessionLock()
    return _default_lock_manager


def locked_session(session_id: str):
    """
    会话锁装饰器

    Usage:
        @locked_session("session_123")
        def update_session(data):
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            lock_manager = get_lock_manager()
            lock = lock_manager.get_lock(session_id)

            with lock:
                return func(*args, **kwargs)

        return wrapper
    return decorator


# ==================== 集成到 PersistentSessionManager ====================

def patch_persistent_session_manager():
    """
    为 PersistentSessionManager 添加会话锁（轻量级）

    使用 @locked_session 装饰关键方法
    """
    try:
        from persistent_session import PersistentSessionManager

        # 包装需要锁的方法
        def make_locked_method(method_name):
            original_method = getattr(PersistentSessionManager, method_name)

            def locked_method(self, *args, **kwargs):
                # 提取 session_id (通常是第一个参数)
                session_id = args[0] if args else getattr(self, 'session_id', None)
                if not session_id:
                    # 无法确定 session_id，直接调用
                    return original_method(self, *args, **kwargs)

                lock_manager = get_lock_manager()
                lock = lock_manager.get_lock(session_id)

                with lock:
                    return original_method(self, *args, **kwargs)

            return locked_method

        # 应用装饰器
        for method_name in ['save_session', 'load_session', 'delete_session', 'list_sessions']:
            if hasattr(PersistentSessionManager, method_name):
                setattr(PersistentSessionManager, method_name, make_locked_method(method_name))

        print("✅ PersistentSessionManager 并发安全补丁已应用 (threading.Lock)")
        return True

    except ImportError:
        print("⚠️  PersistentSessionManager 未找到，跳过并发安全补丁")
        return False


# 测试代码
def test_concurrency_safety():
    """测试并发安全"""
    print("=" * 60)
    print(" 并发安全测试 (threading.Lock)")
    print("=" * 60)

    lock_manager = get_lock_manager()

    # 1. 基本锁功能
    print("\n1. 测试锁获取和释放:")
    test_session = "test_session_001"
    lock = lock_manager.get_lock(test_session)

    with lock:
        print("   ✅ 锁已获取")
        # 模拟工作
        import time
        time.sleep(0.1)
    print("   ✅ 锁已释放")

    # 2. 并发测试
    print("\n2. 测试并发访问 (两个线程):")
    import time

    results = []
    errors = []

    def worker(worker_id: int):
        try:
            lock = lock_manager.get_lock(test_session)
            with lock:
                print(f"   🧑‍🔧 线程 {worker_id}: 获取锁")
                time.sleep(0.2)
                results.append(worker_id)
                print(f"   🧑‍🔧 线程 {worker_id}: 释放锁")
        except Exception as e:
            errors.append((worker_id, str(e)))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    if len(results) == 2 and not errors:
        print("   ✅ 并发测试通过")
    else:
        print(f"   ❌ 并发测试失败: {len(results)} 成功, {len(errors)} 错误")
        for worker_id, err in errors:
            print(f"      线程 {worker_id}: {err}")

    # 清理
    lock_manager.cleanup()
    print("\n✅ 并发安全测试完成！")


if __name__ == "__main__":
    test_concurrency_safety()
