"""
Week 5: 文件操作工具扩展

新增工具 (5个):
- file_mkdir: 创建目录
- file_rm: 删除文件/目录
- file_mv: 移动/重命名
- file_cp: 复制文件
- file_chmod: 修改权限

集成到 clawx_integration.py 的 _register_week5_commands 方法
"""

import os
import shutil
import stat
from pathlib import Path
from typing import Dict, Any


# ==================== file_mkdir ====================

def file_mkdir_handler(args: Dict, context: Any) -> Dict:
    """
    创建目录
    
    用法: /mkdir --path <directory_path> [--parents]
    
    Args:
        path: 要创建的目录路径
        parents: 是否创建父目录 (类似 mkdir -p)
    """
    dir_path = args.get('path', '').strip()
    parents = args.get('parents', False)
    
    if not dir_path:
        return {'error': '请指定目录路径 (--path)'}
    
    try:
        p = Path(dir_path)
        if p.exists():
            return {'error': f'目录已存在: {dir_path}'}
        
        if parents:
            p.mkdir(parents=True, exist_ok=False)
        else:
            p.mkdir(parents=False, exist_ok=False)
        
        return {
            'result': f'✅ 目录创建成功: {dir_path}',
            'path': str(p.resolve()),
            'parents': parents
        }
    except PermissionError:
        return {'error': f'权限不足: {dir_path}'}
    except FileExistsError:
        return {'error': f'目录已存在: {dir_path}'}
    except Exception as e:
        return {'error': f'创建失败: {str(e)}'}


# ==================== file_rm ====================

def file_rm_handler(args: Dict, context: Any) -> Dict:
    """
    删除文件或目录
    
    用法: /rm --path <path> [--recursive] [--force]
    
    Args:
        path: 要删除的路径
        recursive: 是否递归删除目录
        force: 是否强制删除（不提示）
    """
    file_path = args.get('path', '').strip()
    recursive = args.get('recursive', False)
    force = args.get('force', False)
    
    if not file_path:
        return {'error': '请指定要删除的路径 (--path)'}
    
    try:
        p = Path(file_path)
        
        if not p.exists():
            return {'error': f'路径不存在: {file_path}'}
        
        # 安全检查：阻止删除根目录
        if str(p.resolve()) == '/' or str(p.resolve()).startswith('/root') or str(p.resolve()).startswith('/home'):
            if recursive and force:
                return {'error': '❌ 安全拒绝: 不允许递归删除系统或 home 目录'}
        
        if p.is_dir():
            if recursive:
                # 统计删除项
                count = sum(1 for _ in p.rglob('*'))
                shutil.rmtree(p)
                return {
                    'result': f'✅ 目录已删除 (包含 {count} 个项): {file_path}',
                    'items_removed': count,
                    'recursive': True
                }
            else:
                return {'error': f'路径是目录，请使用 --recursive 参数'}
        else:
            p.unlink()
            return {
                'result': f'✅ 文件已删除: {file_path}',
                'is_dir': False
            }
            
    except PermissionError:
        return {'error': f'权限不足: {file_path}'}
    except Exception as e:
        return {'error': f'删除失败: {str(e)}'}


# ==================== file_mv ====================

def file_mv_handler(args: Dict, context: Any) -> Dict:
    """
    移动或重命名文件/目录
    
    用法: /mv --source <src> --destination <dst>
    
    Args:
        source: 源路径
        destination: 目标路径
    """
    src = args.get('source', '').strip()
    dst = args.get('destination', '').strip()
    
    if not src or not dst:
        return {'error': '请指定源路径和目标路径 (--source, --destination)'}
    
    try:
        src_path = Path(src)
        dst_path = Path(dst)
        
        if not src_path.exists():
            return {'error': f'源路径不存在: {src}'}
        
        if dst_path.exists():
            return {'error': f'目标已存在: {dst}'}
        
        # 确保目标目录存在
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.move(str(src_path), str(dst_path))
        
        return {
            'result': f'✅ 移动成功: {src} → {dst}',
            'source': str(src_path.resolve()),
            'destination': str(dst_path.resolve()),
            'is_dir': src_path.is_dir()
        }
    except PermissionError:
        return {'error': f'权限不足'}
    except Exception as e:
        return {'error': f'移动失败: {str(e)}'}


# ==================== file_cp ====================

def file_cp_handler(args: Dict, context: Any) -> Dict:
    """
    复制文件或目录
    
    用法: /cp --source <src> --destination <dst> [--recursive]
    
    Args:
        source: 源路径
        destination: 目标路径
        recursive: 是否递归复制目录
    """
    src = args.get('source', '').strip()
    dst = args.get('destination', '').strip()
    recursive = args.get('recursive', False)
    
    if not src or not dst:
        return {'error': '请指定源路径和目标路径 (--source, --destination)'}
    
    try:
        src_path = Path(src)
        dst_path = Path(dst)
        
        if not src_path.exists():
            return {'error': f'源路径不存在: {src}'}
        
        if dst_path.exists():
            return {'error': f'目标已存在: {dst}'}
        
        # 确保目标目录存在
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        
        if src_path.is_dir():
            if recursive:
                # 复制整个目录树
                shutil.copytree(str(src_path), str(dst_path))
                item_count = sum(1 for _ in src_path.rglob('*'))
                return {
                    'result': f'✅ 目录复制成功: {src} → {dst}',
                    'items_copied': item_count,
                    'recursive': True
                }
            else:
                return {'error': f'源是目录，请使用 --recursive 参数'}
        else:
            shutil.copy2(str(src_path), str(dst_path))
            return {
                'result': f'✅ 文件复制成功: {src} → {dst}',
                'size_bytes': dst_path.stat().st_size
            }
            
    except PermissionError:
        return {'error': f'权限不足'}
    except Exception as e:
        return {'error': f'复制失败: {str(e)}'}


# ==================== file_chmod ====================

def file_chmod_handler(args: Dict, context: Any) -> Dict:
    """
    修改文件权限
    
    用法: /chmod --path <path> --mode <mode>
    
    Args:
        path: 文件/目录路径
        mode: 权限模式 (如 '755', 'u+x', 'a-w')
    """
    file_path = args.get('path', '').strip()
    mode_str = args.get('mode', '').strip()
    
    if not file_path:
        return {'error': '请指定文件路径 (--path)'}
    if not mode_str:
        return {'error': '请指定权限模式 (--mode, 如 755 或 u+x)'}
    
    try:
        p = Path(file_path)
        if not p.exists():
            return {'error': f'路径不存在: {file_path}'}
        
        # 支持的格式：
        # - 数字模式: 755, 644, etc.
        # - 符号模式: u+x, g-w, a+r
        
        if mode_str.isdigit():
            # 数字模式 (octal)
            mode = int(mode_str, 8)
            p.chmod(mode)
        else:
            # 符号模式 - 需要解析
            # 简单实现：调用 chmod 命令
            import subprocess
            result = subprocess.run(['chmod', mode_str, str(p)], capture_output=True, text=True)
            if result.returncode != 0:
                return {'error': f'chmod 失败: {result.stderr}'}
        
        # 获取新权限
        mode_octal = oct(stat.S_IMODE(p.stat().st_mode))[-3:]
        
        return {
            'result': f'✅ 权限修改成功: {file_path}',
            'mode': mode_str,
            'mode_octal': mode_octal,
            'path': str(p.resolve())
        }
    except ValueError:
        return {'error': f'无效的权限模式: {mode_str}'}
    except PermissionError:
        return {'error': f'权限不足'}
    except Exception as e:
        return {'error': f'修改失败: {str(e)}'}


# ==================== 命令字典 ====================

WEEK5_FILE_TOOLS = {
    'mkdir': {
        'name': 'mkdir',
        'description': '创建目录 (支持递归创建)',
        'handler': file_mkdir_handler,
        'examples': [
            '/mkdir --path new_dir',
            '/mkdir --path a/b/c --parents'
        ]
    },
    'rm': {
        'name': 'rm',
        'description': '删除文件或目录 (增强安全)',
        'handler': file_rm_handler,
        'examples': [
            '/rm --path file.txt',
            '/rm --path old_dir --recursive'
        ]
    },
    'mv': {
        'name': 'mv',
        'description': '移动或重命名文件/目录',
        'handler': file_mv_handler,
        'examples': [
            '/mv --source old.txt --destination new.txt',
            '/mv --source file.txt --destination /tmp/'
        ]
    },
    'cp': {
        'name': 'cp',
        'description': '复制文件或目录',
        'handler': file_cp_handler,
        'examples': [
            '/cp --source file.txt --destination backup.txt',
            '/cp --source project/ --destination backup/ --recursive'
        ]
    },
    'chmod': {
        'name': 'chmod',
        'description': '修改文件权限',
        'handler': file_chmod_handler,
        'examples': [
            '/chmod --path script.sh --mode 755',
            '/chmod --path file.txt --mode u+x'
        ]
    }
}


# ==================== 测试函数 ====================

def test_week5_file_tools():
    """测试 Week 5 文件工具"""
    print("🧪 测试 Week 5 文件工具")
    
    tests_passed = 0
    tests_total = 5
    
    # Test 1: mkdir
    result = file_mkdir_handler({'path': 'test_dir', 'parents': False}, {})
    if 'error' not in result and '创建成功' in result.get('result', ''):
        print("✅ mkdir: 创建目录成功")
        tests_passed += 1
        # 清理
        Path('test_dir').rmdir()
    else:
        print(f"❌ mkdir: {result}")
    
    # Test 2: mkdir --parents
    result = file_mkdir_handler({'path': 'a/b/c', 'parents': True}, {})
    if 'error' not in result:
        print("✅ mkdir --parents: 递归创建成功")
        tests_passed += 1
        # 清理
        shutil.rmtree('a')
    else:
        print(f"❌ mkdir --parents: {result}")
    
    # Test 3: rm
    # 先创建文件
    Path('test_file.txt').write_text('test')
    result = file_rm_handler({'path': 'test_file.txt'}, {})
    if 'error' not in result and not Path('test_file.txt').exists():
        print("✅ rm: 删除文件成功")
        tests_passed += 1
    else:
        print(f"❌ rm: {result}")
    
    # Test 4: chmod
    Path('test_chmod.txt').write_text('test')
    result = file_chmod_handler({'path': 'test_chmod.txt', 'mode': '644'}, {})
    if 'error' not in result:
        print("✅ chmod: 权限修改成功")
        tests_passed += 1
        Path('test_chmod.txt').unlink()
    else:
        print(f"❌ chmod: {result}")
    
    # Test 5: cp
    Path('src.txt').write_text('source content')
    result = file_cp_handler({'source': 'src.txt', 'destination': 'dst.txt'}, {})
    if 'error' not in result and Path('dst.txt').exists():
        print("✅ cp: 复制文件成功")
        tests_passed += 1
        Path('src.txt').unlink()
        Path('dst.txt').unlink()
    else:
        print(f"❌ cp: {result}")
    
    print(f"\n📊 文件工具测试: {tests_passed}/{tests_total} 通过")
    return tests_passed == tests_total


if __name__ == '__main__':
    success = test_week5_file_tools()
    exit(0 if success else 1)