"""Lightweight normal CCL playground. Independent of the study recorder."""
from pathlib import Path
import argparse
import json
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog,messagebox,ttk
import playground_model as model
import entry_build

ROOT=model.ROOT
STEPS=[
 ('1 运行','01-run.cclng','先点击“解释运行”，下方会出现 12。把 12 改成 8，再运行，就会出现 8。'),
 ('2 数组','02-array.cclng','方括号里是一组数：[2, 4, 6]。总和把这些数相加，长度数一共有几项。两行分别显示 12 和 3。'),
 ('3 普通读取','03-read.cclng','总和(数据)只是读取。它算出 12，不会改掉数组。输出(数据[0])读取第一项，显示 2；第一项的编号是 0。'),
 ('4 重复读取','04-repeat.cclng','对同一份数据算两次总和，再查看长度。三行依次显示 12、12、3。读取后数据仍然在，也没有深复制。'),
 ('5 函数','05-functions.cclng','“计算总和”是一个有名字的小步骤。主程序调用它两次；它只是读数据，调用后还能查看原数组。先运行，再修改数组里的数字。'),
 ('6 修改','06-change.cclng','变量允许修改；“可变”在函数声明和调用处都写明会修改数组。先显示原总和12，把第一项改为10，再显示20及长度3。'),
]


class Playground:
    def __init__(self,root,compiler=model.COMPILER):
        self.root=root;self.compiler=compiler;self.current=None;self.input_path=None;self.dirty=False;self.busy=False;self.result=None;self.closed=False;self.mailbox=queue.Queue()
        root.title('CCL · 打开、修改、运行');root.geometry('1080x760');root.minsize(820,620)
        bar=ttk.Frame(root,padding=8);bar.pack(fill='x')
        ttk.Button(bar,text='打开文件',command=self.open_file).pack(side='left')
        ttk.Button(bar,text='另存为',command=self.save_as).pack(side='left',padx=6)
        self.run_button=ttk.Button(bar,text='解释运行',command=self.run);self.run_button.pack(side='left',padx=6)
        self.native_button=ttk.Button(bar,text='本机运行（实验）',command=lambda:self.run('native'));self.native_button.pack(side='left',padx=6)
        ttk.Button(bar,text='本机支持范围',command=self.native_scope).pack(side='left',padx=6)
        ttk.Button(bar,text='定位错误',command=self.locate).pack(side='left',padx=6)
        ttk.Button(bar,text='单独了解：消费',command=self.open_consumption).pack(side='right')
        inputs=ttk.Frame(root,padding=8);inputs.pack(fill='x')
        ttk.Button(inputs,text='统计示例',command=self.open_statistics).pack(side='left')
        ttk.Button(inputs,text='选择数据文件',command=self.choose_input).pack(side='left',padx=6)
        ttk.Button(inputs,text='清除绑定',command=lambda:self.bind_input(None)).pack(side='left',padx=6)
        self.input_label=tk.StringVar(value='未绑定数据文件')
        ttk.Label(inputs,textvariable=self.input_label).pack(side='left')
        pane=ttk.Panedwindow(root,orient='horizontal');pane.pack(fill='both',expand=True,padx=8)
        left=ttk.Frame(pane);pane.add(left,weight=1)
        ttk.Label(left,text='从这里选一个例子',padding=6).pack(anchor='w')
        self.list=tk.Listbox(left,exportselection=False,height=8,font=('Microsoft YaHei UI',11),width=20)
        for title,_,_ in STEPS:self.list.insert('end',title)
        self.list.pack(fill='x');self.list.bind('<<ListboxSelect>>',self.select_example)
        ttk.Label(left,text='这里没有测验。\n可以直接运行、修改，\n也可以打开自己的文件。\n不会记录你的耗时或成绩。',padding=8,justify='left').pack(anchor='w')
        right=ttk.Frame(pane);pane.add(right,weight=5)
        self.explanation=tk.StringVar();ttk.Label(right,textvariable=self.explanation,wraplength=740,justify='left',padding=8).pack(fill='x')
        self.file_label=tk.StringVar();ttk.Label(right,textvariable=self.file_label,padding=4).pack(anchor='w')
        frame=ttk.Frame(right);frame.pack(fill='both',expand=True)
        self.editor=tk.Text(frame,undo=True,wrap='none',font=('Microsoft YaHei UI',12),height=16,padx=10,pady=8)
        scroll=ttk.Scrollbar(frame,orient='vertical',command=self.editor.yview);self.editor.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');self.editor.pack(side='left',fill='both',expand=True)
        self.editor.tag_configure('error',background='#ffe0de');self.editor.bind('<<Modified>>',self.modified)
        self.output=tk.Text(right,height=8,font=('Microsoft YaHei UI',11),wrap='word',padx=10,pady=8,state='disabled')
        self.output.pack(fill='both',expand=True,pady=8)
        self.status=tk.StringVar(value='选择解释运行或本机运行；本机不支持时会报错，不会自动切换。')
        ttk.Label(root,textvariable=self.status,padding=8).pack(fill='x')
        root.protocol('WM_DELETE_WINDOW',self.close);root.after(80,self.poll)
        self.load(ROOT/'examples/start/01-run.cclng',STEPS[0][2],confirm=False)
        self.list.selection_set(0)

    def modified(self,event=None):
        if self.editor.edit_modified():
            self.dirty=True;self.invalidate_result();self.editor.edit_modified(False)

    def invalidate_result(self):
        self.result=None;self.editor.tag_remove('error','1.0','end')

    def confirm_discard(self):
        return not self.dirty or messagebox.askyesno('保留修改','当前修改还没保存。是否放弃修改并打开另一份？',parent=self.root)

    def load(self,path,explanation='',confirm=True):
        if self.busy:return False
        if confirm and not self.confirm_discard():return False
        try:
            if path.suffix.lower() not in ('.cclng','.ccl'):raise ValueError('请选择 .cclng 源码文件；.ccir 是 IR。')
            text=path.read_text(encoding='utf-8')
        except (OSError,UnicodeError,ValueError) as e:messagebox.showerror('无法打开',str(e),parent=self.root);return False
        self.current=path;self.editor.delete('1.0','end');self.editor.insert('1.0',text);self.editor.edit_modified(False)
        self.dirty=False;self.result=None;self.file_label.set(str(path));self.explanation.set(explanation or '修改代码后点“运行”。原文件只在你点击“另存为”时写入。')
        self.show('点击“解释运行”查看结果；也可显式选择“本机运行（实验）”。');return True

    def select_example(self,event=None):
        indices=self.list.curselection()
        if indices:
            _,name,description=STEPS[indices[0]];self.load(ROOT/'examples/start'/name,description)

    def open_file(self):
        if self.busy:return
        name=filedialog.askopenfilename(parent=self.root,filetypes=[('CCL源码','*.cclng *.ccl')],initialdir=ROOT/'examples')
        if name:self.load(Path(name))

    def open_statistics(self):
        self.load(ROOT/'examples/bound-input/statistics-zh.cclng','先选择数据文件，再选择解释或本机运行。五行依次为：数量、总和、最小值、最大值、大于阈值的数量。阈值在主程序第一行。')

    def choose_input(self):
        if self.busy:return
        name=filedialog.askopenfilename(parent=self.root,title='选择每行一个整数的UTF-8数据文件',filetypes=[('文本数据','*.txt'),('所有文件','*.*')])
        if name:self.bind_input(Path(name))

    def bind_input(self,path):
        if self.busy:return
        self.input_path=Path(path).resolve() if path is not None else None
        self.input_label.set(str(self.input_path) if self.input_path else '未绑定数据文件')
        self.invalidate_result();self.show('输入绑定已更新。请重新运行；只有源码中的读取操作会读取该文件。')

    def save_as(self):
        if self.busy:return
        name=filedialog.asksaveasfilename(parent=self.root,defaultextension='.cclng',filetypes=[('CCL源码','*.cclng')])
        if not name:return
        try:
            path=Path(name)
            if path.suffix.lower()!='.cclng':raise ValueError('新源码请保存为 .cclng。')
            path.write_bytes(self.editor.get('1.0','end-1c').encode('utf-8'))
            self.current=path;self.dirty=False;self.invalidate_result();self.file_label.set(str(path));self.status.set('已保存；请重新运行。')
            self.show('已保存。请重新运行以查看这份文件的结果。')
        except (OSError,ValueError) as e:messagebox.showerror('无法保存',str(e),parent=self.root)

    def open_consumption(self):
        if self.busy:return
        self.load(ROOT/'examples/start/ownership/consume.cclng','进阶单独说明：消费表示把数据的使用权交给函数，之后原变量不能再读。普通求和不需要它。这个例子有意保留错误：删除声明和调用中的“消费”，就能继续只读复用。')

    def show(self,text):
        self.output.configure(state='normal');self.output.delete('1.0','end');self.output.insert('1.0',text);self.output.configure(state='disabled')

    def native_scope(self):
        messagebox.showinfo('本机有限子集',
            '支持整数、浮点计算、布尔、整数数组和普通函数，含只读、可变、消费和拥有数组返回。\n\n'
            '支持本次绑定的UTF-8逐行整数输入；统计示例输出五个整数。不是通用文件读写。\n\n'
            '暂不支持文本值，以及文本、整个数组、浮点数的直接输出。函数规模也有实验限额。\n\n'
            '需要现有GCC工具链。出现不支持诊断后，可自行选择解释运行；程序不会自动改换方式。',parent=self.root)

    def run(self,mode='interpret'):
        if self.busy:return
        source=self.editor.get('1.0','end-1c');original=self.current;input_path=self.input_path;self.busy=True;self.invalidate_result()
        self.run_button.configure(state='disabled');self.native_button.configure(state='disabled');self.editor.configure(state='disabled')
        self.status.set('正在本机编译并运行……' if mode=='native' else '正在解释运行……')
        def work():
            try:answer=(model.run_buffer(source,original,compiler=self.compiler,mode=mode,**({'input_path':input_path} if input_path is not None else {})),None)
            except Exception as e:answer=(None,str(e))
            self.mailbox.put(answer)
        threading.Thread(target=work,daemon=True).start()

    def poll(self):
        if self.closed:return
        try:
            result,error=self.mailbox.get_nowait()
            self.busy=False;self.run_button.configure(state='normal');self.native_button.configure(state='normal');self.editor.configure(state='normal');self.result=result
            self.show(error or model.display_result(result));self.status.set('运行结束；可修改后再运行。')
            if result and result['diagnostic']:self.locate()
        except queue.Empty:pass
        self.root.after(80,self.poll)

    def locate(self):
        if not self.result or not self.result['position']:return
        index=self.result['position']['tk_index'];self.editor.tag_remove('error','1.0','end')
        self.editor.tag_add('error',index,index+'+1c');self.editor.mark_set('insert',index);self.editor.see(index);self.editor.focus_set()

    def close(self):
        if not self.confirm_discard():return
        self.closed=True;self.root.destroy()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--smoke-test',action='store_true');parser.add_argument('--build-receipt',type=Path);args=parser.parse_args()
    if not args.build_receipt and not args.smoke_test:
        from launch_playground import main as launch
        return launch([])
    compiler=model.COMPILER
    if args.build_receipt:
        try:compiler,identity=entry_build.validate_receipt(args.build_receipt)
        except entry_build.EntryError as error:
            import sys
            print(error.code+': '+str(error),file=sys.stderr);return 1
    root=tk.Tk()
    if args.smoke_test:root.withdraw()
    app=Playground(root,compiler)
    if args.build_receipt:entry_build.write_json(args.build_receipt.parent/'window-ready.json',dict(compiler=str(compiler),sha256=identity['binary']['sha256'],identity_verified=True,gui_constructed=True))
    if args.smoke_test:
        root.update_idletasks();root.update()
        assert app.editor.get('1.0','end-1c').startswith('#!ccl locale=zh-CN')
        def wait_for_run():
            deadline=time.monotonic()+25
            while app.busy and time.monotonic()<deadline:
                root.update();time.sleep(0.01)
            assert not app.busy and app.result,app.output.get('1.0','end')
        app.run_button.invoke();wait_for_run()
        assert app.result['payload']['output']==['12']
        app.editor.delete('1.0','end');app.editor.insert('1.0','#!ccl locale=zh-CN\n函数 主程序():\n    输出(1 / 0)\n')
        root.update();app.run_button.invoke();wait_for_run()
        assert app.result['diagnostic']['code']=='E_DIV_ZERO' and app.editor.tag_ranges('error')
        assert '第 3 行' in app.output.get('1.0','end')
        example=ROOT/'examples/start/05-functions.cclng';before=example.read_bytes()
        app.load(example,confirm=False);root.update()
        app.run_button.invoke();wait_for_run();assert app.result['payload']['output']==['12','12','3']
        app.native_button.invoke();wait_for_run();assert app.result['mode']=='native' and app.result['payload']['output']==['12','12','3']
        edited=app.editor.get('1.0','end-1c').replace('[2, 4, 6]','[3, 4, 7]')
        app.editor.delete('1.0','end');app.editor.insert('1.0',edited);root.update()
        app.run_button.invoke();wait_for_run();assert app.result['payload']['output']==['14','14','3']
        app.native_button.invoke();wait_for_run();assert app.result['payload']['output']==['14','14','3']
        app.editor.delete('1.0','end');app.editor.insert('1.0','#!ccl locale=en\nfn main():\n    print([1,2])\n');root.update()
        app.native_button.invoke();wait_for_run()
        assert app.result['mode']=='native' and app.result['diagnostic']['code']=='E_NATIVE_SUBSET' and app.editor.tag_ranges('error')
        assert example.read_bytes()==before
        app.load(ROOT/'examples/bound-input/statistics-zh.cclng',confirm=False)
        app.bind_input(ROOT/'examples/bound-input/numbers.txt')
        input_results=[]
        for mode in ('interpret','native'):
            app.run(mode);wait_for_run()
            assert app.result['payload']['output']==['6','44','-5','20','2']
            input_results.append(app.result)
        if args.build_receipt:
            entry_build.write_json(args.build_receipt.parent/'bound-input-smoke.json',dict(
                compiler=str(compiler),compiler_sha256=entry_build.sha(compiler),
                input_sha256=entry_build.sha(ROOT/'examples/bound-input/numbers.txt'),results=input_results))
        print(json.dumps(dict(gui_constructed=True,run_button_and_worker=True,example_run=True,edit_and_both_modes=True,native_rejection_highlight=True,error_highlight=True,tk_version=tk.TkVersion,participant_retest=False)))
        root.destroy();return
    root.mainloop()


if __name__=='__main__':raise SystemExit(main())
