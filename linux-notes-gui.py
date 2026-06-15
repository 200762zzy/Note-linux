import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
from datetime import datetime, date
import queue
import os

REPO_PATH = os.path.dirname(os.path.abspath(__file__))


class GitManager:
    def __init__(self, repo_path):
        self.repo_path = repo_path

    def _run(self, args, timeout=60):
        cmd = ['git'] + args
        try:
            proc = subprocess.run(
                cmd, cwd=self.repo_path,
                capture_output=True, text=True,
                timeout=timeout, encoding='utf-8', errors='replace'
            )
            return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
        except subprocess.TimeoutExpired:
            return -1, '', '操作超时'
        except FileNotFoundError:
            return -1, '', '未找到 git 命令，请确认已安装 Git'
        except Exception as e:
            return -1, '', str(e)

    def has_changes(self):
        code, out, _ = self._run(['status', '--porcelain'])
        return code == 0 and bool(out)

    def add_commit_push(self, message=None):
        msg = message or f'自动备份 {datetime.now().strftime("%Y-%m-%d %H:%M")}'
        code, _, err = self._run(['add', '-A'])
        if code != 0:
            return False, f'add 失败: {err}'
        code, _, err = self._run(['commit', '-m', msg])
        if code != 0:
            lower = (err + ' ').lower()
            if 'nothing to commit' in lower or 'nothing added to commit' in lower:
                return False, '无变更，跳过提交'
            return False, f'commit 失败: {err}'
        code, _, err = self._run(['push', '-u', 'origin', 'main'])
        if code != 0:
            return False, f'push 失败: {err}'
        return True, '推送成功'

    def get_log(self, count=30):
        code, out, _ = self._run([
            'log', '--oneline', f'-{count}',
            '--pretty=format:%h|%ad|%s', '--date=short'
        ])
        if code == 0 and out:
            lines = out.split('\n')
            result = []
            for line in lines:
                parts = line.split('|', 2)
                if len(parts) == 3:
                    result.append((parts[0], parts[1], parts[2]))
            return result
        return []

    def get_current_commit(self):
        code, out, _ = self._run(['rev-parse', '--short', 'HEAD'])
        return out if code == 0 else '无提交'

    def get_ahead_behind(self):
        code, out, _ = self._run([
            'rev-list', '--count', '--left-right',
            'origin/main...HEAD'
        ])
        if code == 0 and out:
            parts = out.replace('\t', ' ').split()
            if len(parts) >= 2:
                return parts[1], parts[0]
        return '?', '?'

    def reset_soft(self, commit):
        return self._run(['reset', '--soft', commit])

    def reset_hard(self, commit):
        self._run(['stash', 'push', '-m',
                   f'回退前备份 {datetime.now().strftime("%Y-%m-%d %H:%M")}'])
        return self._run(['reset', '--hard', commit])

    def checkout_file(self, commit, filepath):
        return self._run(['checkout', commit, '--', filepath])

    def ls_files(self, commit='HEAD'):
        code, out, _ = self._run(['ls-tree', '--name-only', '-r', commit])
        if code == 0 and out:
            return out.split('\n')
        return []

    def stash_list(self):
        code, out, _ = self._run(['stash', 'list'])
        return out.split('\n') if out else []

    def get_status_detail(self):
        code, out, _ = self._run(['status'])
        return out if code == 0 else ''


class FileSelectDialog:
    def __init__(self, parent, commit, files):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f'选择要恢复的文件 - {commit}')
        self.dialog.geometry('520x420')
        self.dialog.transient(parent)
        self.dialog.grab_set()

        ttk.Label(self.dialog,
                  text=f'从 {commit} 恢复文件（双击或选中后确认）:',
                  font=('Microsoft YaHei', 9)).pack(pady=5)

        f_top = ttk.Frame(self.dialog)
        f_top.pack(fill='both', expand=True, padx=5, pady=5)

        self.listbox = tk.Listbox(f_top, font=('Consolas', 9))
        vsb = ttk.Scrollbar(f_top, orient='vertical', command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=vsb.set)
        self.listbox.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        for f in files:
            self.listbox.insert('end', f)

        self.listbox.bind('<Double-Button-1>', lambda e: self._select())

        btn_f = ttk.Frame(self.dialog)
        btn_f.pack(pady=5)
        ttk.Button(btn_f, text='确认恢复', command=self._select).pack(side='left', padx=5)
        ttk.Button(btn_f, text='取消', command=self.dialog.destroy).pack(side='left', padx=5)

    def _select(self):
        sel = self.listbox.curselection()
        if sel:
            self.result = self.listbox.get(sel[0])
        self.dialog.destroy()


class NotesApp:
    def __init__(self, root):
        self.root = root
        self.git = GitManager(REPO_PATH)
        self.schedule_enabled = tk.BooleanVar(value=False)
        self.schedule_hour = tk.StringVar(value='18')
        self.schedule_min = tk.StringVar(value='00')
        self.last_push_date = None
        self.log_queue = queue.Queue()
        self._running = True

        self.root.title('Linux 笔记管理工具')
        self.root.geometry('880x660')
        self.root.minsize(750, 550)

        self._build_ui()
        self._poll_queue()
        self.root.after(500, self._refresh_all)
        self._start_scheduler()

    def _build_ui(self):
        top = ttk.Frame(self.root, padding=5)
        top.pack(fill='x')

        self.stat_label = ttk.Label(top, font=('Microsoft YaHei', 9))
        self.stat_label.pack(side='left')

        self.refresh_btn = ttk.Button(top, text='刷新', command=self._refresh_all)
        self.refresh_btn.pack(side='right', padx=2)

        paned = ttk.PanedWindow(self.root, orient='horizontal')
        paned.pack(fill='both', expand=True, padx=5, pady=2)

        left = ttk.Frame(paned)
        paned.add(left, weight=0)

        ttk.Button(left, text='立即推送', width=16,
                   command=self._do_push).pack(pady=2, fill='x')
        ttk.Button(left, text='查看状态详情', width=16,
                   command=self._show_status).pack(pady=2, fill='x')
        ttk.Button(left, text='查看备份栈', width=16,
                   command=self._show_stash).pack(pady=2, fill='x')

        sched = ttk.LabelFrame(left, text='定时推送', padding=5)
        sched.pack(pady=10, fill='x')

        self.sched_cb = ttk.Checkbutton(sched, text='启用定时推送',
                                        variable=self.schedule_enabled,
                                        command=self._update_schedule_label)
        self.sched_cb.pack(anchor='w')

        tf = ttk.Frame(sched)
        tf.pack(pady=3)
        ttk.Label(tf, text='时间:').pack(side='left')
        hours = [f'{i:02d}' for i in range(24)]
        mins = [f'{i:02d}' for i in range(60)]
        h_cb = ttk.Combobox(tf, textvariable=self.schedule_hour, values=hours,
                            width=3, state='readonly')
        h_cb.pack(side='left')
        ttk.Label(tf, text=':').pack(side='left')
        m_cb = ttk.Combobox(tf, textvariable=self.schedule_min, values=mins,
                            width=3, state='readonly')
        m_cb.pack(side='left')

        self.next_label = ttk.Label(sched, text='下次执行: --',
                                    font=('Microsoft YaHei', 8))
        self.next_label.pack(anchor='w', pady=2)

        right = ttk.Frame(paned)
        paned.add(right, weight=1)

        hist_frame = ttk.LabelFrame(right, text='提交历史', padding=3)
        hist_frame.pack(fill='both', expand=True)

        cols = ('hash', 'date', 'msg')
        self.tree = ttk.Treeview(hist_frame, columns=cols, show='headings', height=12)
        self.tree.heading('hash', text='Hash')
        self.tree.heading('date', text='日期')
        self.tree.heading('msg', text='提交信息')
        self.tree.column('hash', width=75)
        self.tree.column('date', width=85)
        self.tree.column('msg', width=350)

        vsb = ttk.Scrollbar(hist_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        reset_f = ttk.LabelFrame(right, text='回退', padding=5)
        reset_f.pack(fill='x', pady=5)

        self.reset_mode = tk.StringVar(value='soft')
        ttk.Radiobutton(reset_f, text='保留修改 (soft) - 仅移动 HEAD，工作区不变',
                        variable=self.reset_mode, value='soft').pack(anchor='w')
        ttk.Radiobutton(reset_f, text='完全覆盖 (hard) - 丢弃工作区修改（自动 stash 备份）',
                        variable=self.reset_mode, value='hard').pack(anchor='w')

        btn_f = ttk.Frame(reset_f)
        btn_f.pack(pady=5)
        ttk.Button(btn_f, text='回退到选中版本',
                   command=self._do_reset).pack(side='left', padx=3)
        ttk.Button(btn_f, text='从选中版本恢复文件',
                   command=self._do_restore_file).pack(side='left', padx=3)

        log_frame = ttk.LabelFrame(self.root, text='日志', padding=3)
        log_frame.pack(fill='x', padx=5, pady=(0, 5))

        self.log_txt = tk.Text(log_frame, height=7, font=('Consolas', 9),
                               wrap='word', state='disabled')
        log_vsb = ttk.Scrollbar(log_frame, orient='vertical', command=self.log_txt.yview)
        self.log_txt.configure(yscrollcommand=log_vsb.set)
        self.log_txt.pack(side='left', fill='both', expand=True)
        log_vsb.pack(side='right', fill='y')

    # ---- Queue / thread-safe logging ----

    def _log(self, msg):
        self.log_queue.put(msg)

    def _poll_queue(self):
        while not self.log_queue.empty():
            msg = self.log_queue.get_nowait()
            self.log_txt.configure(state='normal')
            ts = datetime.now().strftime('%H:%M:%S')
            self.log_txt.insert('end', f'[{ts}] {msg}\n')
            self.log_txt.see('end')
            self.log_txt.configure(state='disabled')
        self.root.after(200, self._poll_queue)

    # ---- Refresh ----

    def _refresh_all(self):
        self._log('刷新状态...')
        threading.Thread(target=self._do_refresh, daemon=True).start()

    def _do_refresh(self):
        commit = self.git.get_current_commit()
        ahead, behind = self.git.get_ahead_behind()
        changes = self.git.has_changes()
        logs = self.git.get_log()
        self.root.after(0, self._update_ui, commit, ahead, behind, changes, logs)
        self._log('状态已刷新')

    def _update_ui(self, commit, ahead, behind, changes, logs):
        parts = [f'当前: {commit}']
        if ahead != '?' and behind != '?':
            parts.append(f'领先 {ahead} / 落后 {behind}')
        parts.append('有未提交更改' if changes else '工作区干净')
        self.stat_label.config(text=' | '.join(parts))

        for item in self.tree.get_children():
            self.tree.delete(item)
        for h, d, m in logs:
            self.tree.insert('', 'end', values=(h, d, m))

        self._update_schedule_label()

    # ---- Status ----

    def _show_status(self):
        threading.Thread(target=self._do_show_status, daemon=True).start()

    def _do_show_status(self):
        detail = self.git.get_status_detail()
        self.root.after(0, lambda: messagebox.showinfo('状态详情', detail or '无信息'))

    # ---- Push ----

    def _do_push(self):
        self._log('开始推送...')
        threading.Thread(target=self._do_push_thread, daemon=True).start()

    def _do_push_thread(self):
        if not self.git.has_changes():
            self._log('无变更，跳过推送')
            self.root.after(0, lambda: messagebox.showinfo('提示', '没有需要提交的变更'))
            return
        ok, msg = self.git.add_commit_push()
        self._log(msg)
        self.root.after(0, self._refresh_all)
        if ok:
            self.last_push_date = date.today()

    # ---- Scheduler ----

    def _start_scheduler(self):
        def run():
            while self._running:
                if self.schedule_enabled.get():
                    now = datetime.now()
                    target_h = int(self.schedule_hour.get())
                    target_m = int(self.schedule_min.get())
                    if now.hour == target_h and now.minute == target_m:
                        if self.last_push_date != date.today():
                            self._log(f'定时推送触发 ({target_h:02d}:{target_m:02d})')
                            if self.git.has_changes():
                                ok, msg = self.git.add_commit_push()
                                self._log(f'定时推送: {msg}')
                                if ok:
                                    self.last_push_date = date.today()
                                self.root.after(0, self._refresh_all)
                            else:
                                self._log('定时推送: 无变更，跳过')
                                self.last_push_date = date.today()
                time.sleep(30)

        t = threading.Thread(target=run, daemon=True)
        t.start()

    def _update_schedule_label(self):
        if self.schedule_enabled.get():
            txt = f'下次执行: 每日 {self.schedule_hour.get()}:{self.schedule_min.get()}'
        else:
            txt = '定时推送: 已关闭'
        self.next_label.config(text=txt)

    # ---- Reset ----

    def _do_reset(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('提示', '请先在提交历史中选择一个版本')
            return
        values = self.tree.item(sel[0], 'values')
        commit = values[0]
        commit_msg = values[2]
        mode = self.reset_mode.get()

        if mode == 'hard':
            ok = messagebox.askyesno(
                '确认硬回退',
                f'将要完全覆盖到 {commit} ({commit_msg[:30]}...)\n\n'
                '当前工作区的修改会自动 stash 备份。\n确定要继续吗？',
                icon='warning'
            )
            if not ok:
                return
        else:
            ok = messagebox.askyesno(
                '确认回退',
                f'将要 soft reset 到 {commit} ({commit_msg[:30]}...)\n'
                '工作区修改将保留。\n确定要继续吗？'
            )
            if not ok:
                return

        self._log(f'开始回退到 {commit} (mode={mode})...')
        threading.Thread(target=self._do_reset_thread,
                         args=(commit, mode), daemon=True).start()

    def _do_reset_thread(self, commit, mode):
        if mode == 'soft':
            code, out, err = self.git.reset_soft(commit)
        else:
            code, out, err = self.git.reset_hard(commit)
        if code == 0:
            self._log(f'回退成功: {commit}')
        else:
            self._log(f'回退失败: {err}')
        self.root.after(0, self._refresh_all)

    # ---- Restore single file ----

    def _do_restore_file(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('提示', '请先在提交历史中选择一个版本')
            return
        values = self.tree.item(sel[0], 'values')
        commit = values[0]

        files = self.git.ls_files(commit)
        if not files:
            messagebox.showerror('错误', f'无法获取 {commit} 的文件列表')
            return

        dialog = FileSelectDialog(self.root, commit, files)
        self.root.wait_window(dialog.dialog)
        selected = dialog.result
        if not selected:
            return

        self._log(f'恢复文件 {selected} 来自 {commit}...')
        threading.Thread(target=self._do_restore_thread,
                         args=(commit, selected), daemon=True).start()

    def _do_restore_thread(self, commit, filepath):
        code, out, err = self.git.checkout_file(commit, filepath)
        if code == 0:
            self._log(f'文件 {filepath} 已恢复')
        else:
            self._log(f'文件恢复失败: {err}')
        self.root.after(0, self._refresh_all)

    # ---- Stash ----

    def _show_stash(self):
        threading.Thread(target=self._do_show_stash, daemon=True).start()

    def _do_show_stash(self):
        lst = self.git.stash_list()
        msg = '\n'.join(lst) if lst else '备份栈为空'
        self.root.after(0, lambda: messagebox.showinfo('备份栈 (stash)', msg))

    def on_close(self):
        self._running = False
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = NotesApp(root)
    root.protocol('WM_DELETE_WINDOW', app.on_close)
    root.mainloop()
