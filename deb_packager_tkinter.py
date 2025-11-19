import os
import shutil
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

class DebPackagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("debパッケージ作成ツール")
        self.root.geometry("400x320")

        self.exec_path = ""
        self.icon_path = ""

        self.create_widgets()

    def create_widgets(self):
        # 実行ファイル選択
        self.exec_label = tk.Label(self.root, text="PyInstaller実行ファイルを選択")
        self.exec_label.pack(pady=5)
        self.exec_button = tk.Button(self.root, text="実行ファイルを選ぶ", command=self.select_exec)
        self.exec_button.pack()

        # アイコン選択
        self.icon_label = tk.Label(self.root, text="アイコン画像 (64x64 PNG) を選択")
        self.icon_label.pack(pady=5)
        self.icon_button = tk.Button(self.root, text="アイコンを選ぶ", command=self.select_icon)
        self.icon_button.pack()

        # アプリ名・バージョン入力
        self.name_entry = tk.Entry(self.root)
        self.name_entry.insert(0, "アプリ名（例: my_app）")
        self.name_entry.pack(pady=5)

        self.version_entry = tk.Entry(self.root)
        self.version_entry.insert(0, "バージョン（例: 1.0.0）")
        self.version_entry.pack(pady=5)

        # 実行ボタン
        self.create_button = tk.Button(self.root, text="パッケージ作成", command=self.create_package)
        self.create_button.pack(pady=10)

    def select_exec(self):
        path = filedialog.askopenfilename(title="実行ファイルを選択")
        if path:
            self.exec_path = path
            self.exec_label.config(text=f"選択済: {os.path.basename(path)}")

    def select_icon(self):
        path = filedialog.askopenfilename(title="アイコン画像を選択", filetypes=[("PNG画像", "*.png")])
        if path:
            self.icon_path = path
            self.icon_label.config(text=f"選択済: {os.path.basename(path)}")

    def create_package(self):
        app_name = self.name_entry.get().strip()
        version = self.version_entry.get().strip()

        if not all([app_name, version, self.exec_path, self.icon_path]):
            messagebox.showwarning("入力不足", "すべての項目を入力・選択してください")
            return

        deb_dir = f"{app_name}_deb"
        os.makedirs(f"{deb_dir}/DEBIAN", exist_ok=True)
        os.makedirs(f"{deb_dir}/usr/local/bin", exist_ok=True)
        os.makedirs(f"{deb_dir}/usr/share/applications", exist_ok=True)
        os.makedirs(f"{deb_dir}/usr/share/icons/hicolor/64x64/apps", exist_ok=True)

        # 実行ファイルとアイコンコピー
        shutil.copy(self.exec_path, f"{deb_dir}/usr/local/bin/{app_name}")
        os.chmod(f"{deb_dir}/usr/local/bin/{app_name}", 0o755)
        shutil.copy(self.icon_path, f"{deb_dir}/usr/share/icons/hicolor/64x64/apps/{app_name}.png")

        # controlファイル
        with open(f"{deb_dir}/DEBIAN/control", "w") as f:
            f.write(f"""Package: {app_name}
Version: {version}
Section: utils
Priority: optional
Architecture: amd64
Depends: python3
Maintainer: Your Name <you@example.com>
Description: PyInstallerで作成した{app_name}のdebパッケージです。
""")

        # .desktopファイル
        with open(f"{deb_dir}/usr/share/applications/{app_name}.desktop", "w") as f:
            f.write(f"""[Desktop Entry]
Name={app_name}
Exec=/usr/local/bin/{app_name}
Icon={app_name}
Type=Application
Categories=Utility;
Terminal=false
""")

        # パッケージ作成
        subprocess.run(["dpkg-deb", "--build", deb_dir])

        # ファイル名を変更（バージョン付き）
        deb_output = f"{deb_dir}.deb"
        final_name = f"{app_name}_{version}.deb"
        shutil.move(deb_output, final_name)

        messagebox.showinfo("完了", f"{final_name} を作成しました")

if __name__ == "__main__":
    root = tk.Tk()
    app = DebPackagerApp(root)
    root.mainloop()

