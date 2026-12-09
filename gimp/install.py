#!/usr/bin/env python3
"""Install only the two new plugin files; never replace an existing folder."""
import argparse
from pathlib import Path
import shutil
import tempfile


def main():
    parser = argparse.ArgumentParser(description='GIMP 3のプラグインフォルダーへLazilyColorAdjustを配置します。')
    parser.add_argument('--target', required=True, type=Path,
                        help='GIMPの設定画面に表示されるユーザー用plug-insフォルダー')
    args = parser.parse_args()
    source = Path(__file__).resolve().parent / 'plug-ins/lazily-color-adjust'
    target = args.target.expanduser().resolve()
    destination = target / 'lazily-color-adjust'
    if destination.exists() or destination.is_symlink():
        parser.error(f'既存フォルダーを保護するため中止しました：{destination}')
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.lca-install-', dir=target) as temporary:
        stage = Path(temporary) / 'lazily-color-adjust'
        stage.mkdir()
        for name in ('lazily-color-adjust.py', 'lca_core.py'):
            shutil.copy2(source / name, stage / name)
        (stage / 'lazily-color-adjust.py').chmod(0o755)
        (stage / 'lca_core.py').chmod(0o644)
        stage.rename(destination)
    print(f'配置しました：{destination}')
    print('GIMPで作業中の画像を保存してから再起動してください。色メニューに追加されます。')


if __name__ == '__main__':
    main()
