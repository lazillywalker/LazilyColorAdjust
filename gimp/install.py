#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Install the GIMP 3 plug-in. Upgrades keep a complete backup."""
import argparse
from datetime import datetime
from pathlib import Path
import shutil
import tempfile


def install(target, upgrade=False):
    source = Path(__file__).resolve().parent / 'plug-ins/lazily-color-adjust'
    target = Path(target).expanduser().resolve()
    destination = target / 'lazily-color-adjust'
    if destination.is_symlink():
        raise ValueError('Refusing a symbolic-link destination. / シンボリックリンクの配置先は更新しません。')
    exists = destination.exists()
    if exists and not upgrade:
        raise ValueError('Already installed. Use --upgrade to update with a backup. / 既存版があります。バックアップ付き更新には --upgrade を指定してください。')
    if exists and (not destination.is_dir() or not (destination/'lazily-color-adjust.py').is_file()):
        raise ValueError('The existing folder is not a recognized installation. / 既存フォルダーをプラグインとして確認できません。')
    target.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(prefix='.lca-install-', dir=target) as temporary:
        stage = Path(temporary) / 'lazily-color-adjust'
        stage.mkdir()
        for name in ('lazily-color-adjust.py', 'lca_core.py', 'lca_i18n.py'):
            shutil.copy2(source/name, stage/name)
        shutil.copytree(source/'locale',stage/'locale')
        (stage/'lazily-color-adjust.py').chmod(0o755)
        for name in ('lca_core.py','lca_i18n.py'):
            (stage/name).chmod(0o644)
        if exists:
            backup = target.parent/'lca-plugin-backups'/('lazily-color-adjust-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
            backup.parent.mkdir(parents=True,exist_ok=True)
            destination.rename(backup)
        try:
            stage.rename(destination)
        except Exception:
            if backup:
                backup.rename(destination)
            raise
    return destination, backup


def main():
    parser = argparse.ArgumentParser(description='Install LazilyColorAdjust for GIMP 3 / GIMP 3用プラグインを配置')
    parser.add_argument('--target',required=True,type=Path,help='User plug-ins folder shown in GIMP Preferences / GIMP設定に表示されるユーザー用フォルダー')
    parser.add_argument('--upgrade',action='store_true',help='Keep a backup and replace an existing installation / バックアップを残して既存版を更新')
    args = parser.parse_args()
    try:
        destination,backup=install(args.target,args.upgrade)
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(f'Installed / 配置しました: {destination}')
    if backup:
        print(f'Backup / 旧版のバックアップ: {backup}')
    print('Save your work and restart GIMP. / 作業中の画像を保存してGIMPを再起動してください。')


if __name__=='__main__':
    main()
