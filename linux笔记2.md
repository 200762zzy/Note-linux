# linux笔记2

## 打包压缩和解压缩

为什么要打包压缩：要**进行网络传输** 空间换时间



* linux操作系统 默认支持的压缩格式：gzip bzip2。 默认 这两种压缩格式只能压缩单体文件 不支持打包 压缩后原文件消失
* 在linux/unix中压缩和解压缩 ，借助tar命令来完成，tar的作用是“打包”

### 压缩

* zip（需要手动下载）
  * apt install zip
  * 语法 zip  选项 打包名称 打包文件/目录 打包文件2/目录2 ......
  * 选项
    * -r 递归打包 注意打包目录时千万要注意带上这个要不然打的就是一个空目录
* rzsz (windows与linux互相传输)
  * sz:linux->windows
  * rz:windows->linux

* 格式：**tar zcvf 压缩包名.tar.gz 压缩原材料**

  * z:使用gzip压缩格式 如果是bzip2 ，将z替换为j就可以了
  * c: 创建压缩包
  * v：显示压缩过程
  * f：指定压缩包包名 f必须是最后一个参数，后面紧跟压缩包名称

* 注意事项：

  * 压缩式，压缩包的后缀名 ，系统 不做强制要求。但是为了后期使用方便 我们一个根据实际压缩情况选择合适的压缩名

* ```shell
  #gzip格式
  tar zcvf test2vim.tar.gz testdir test.txt
  #bzip2格式
  tar zcvf test2vim.tar.gz testdir test.txt
  ```

### 解压缩

* unzip :

  * 语法 unzip  压缩包名 选项

  * 选项：

    * -d  在指定目录下解包

      ```shell
      unzip lesson5.zip -d test
      ```

    * 

* 格式：**tar zxvf 压缩包名.tar.gz ----直接解压缩到当前目录**

  * x：解压缩

* ```shell
  tar zxvf test2vim.tar.gz
  ```

* 将解压缩的文件存储到指目录。 使用参数-C

  * ```shell
    tar zxvf test2vim.tar.gz -C outdir
    ```

## 离线安装 

### 安装

* 语法：sudo dpkg -i 安装包名

### 卸载

* 语法：sudo  dpkg -r 软件名

## Vim

### vim的三种工作模式

* 命令模式
  * 进入vim/vi 后 自动处于的一直模式
  * 在此种模式下 用户输入的所有内容都被当做命令执行
* 编辑模式
  * 编写代码
* 末行模式
  * 在此种模式下 写入的指令的 都被当做末行命令

![image-20260610203557734](C:\Users\z'z'y\AppData\Roaming\Typora\typora-user-images\image-20260610203557734.png)

### 切换编辑模式

* i: 改变工作模式为编辑模式 向光标前插入-----首选
* a: 改变工作模式为编辑模式 向光标后插入
* o:改变工作模式为编辑模式 向光标下一行插入-----首选
* I:改变工作模式为编辑模式 向光标所在行行首插入
* A：改变工作模式为编辑模式 向光标所在行行尾部插入
* O: 改变工作模式为编辑模式 向光标上一行插入
* s: 改变工作模式为编辑模式  删除光标选中的字符
* S: 改变工作模式为编辑模式  删除光标所在行的所有数据

### 保存和退出

* 命令模式

  * ZZ(大写)

* 末行模式

  * w：保存
  * q:退出

  * q!:强制退出不保存
  * x：保存退出

### 光标移动

* hjkl:左下上右----练到熟练度等同于wasd 
* G:文件的末行
* gg: 文件的首行
* gg=G :自动排版(缩进，对齐)
* 0:不改变工作模式将光标移动至本行行首
* $:不改变工作模式将光标移动至本行行尾
* NG:不改变工作模式，跳转至N行
* ，末行模式，跳转至指定行：
  * ：N回车。——跳转至第N行

### 复制粘贴

* 单行复制:
  * 光标移动至待复制行 放在任意字符上 yy复制本行 移动光标至目标位置 p向下粘贴 P向上粘贴
* 多行复制:
  * 光标移动至要复制的第一行 然后输入要复制的行数 再输入yy p向下粘贴 P向上粘贴
* 片段复制
  * 光标移动至要复制的=首个字母上 按 v进入可视界面 然后移动光标 再输入y复制 p向后粘贴 P向前粘
* 复制一个单词:
  * 移动光标至单词的第一个字母 然后按下yw  p向下粘贴 P向上粘贴

### 撤销和反撤销

* 撤销：命令模式 u
* 反撤销 ：ctrl+r

### 剪切，删除

* vim中剪切后不粘贴就是删除

* 单行剪切:
  * 光标移动至待剪切行 放在任意字符上 dd剪切本行 移动光标至目标位置 p向下粘贴 P向上粘贴
* 多行剪切:
  * 光标移动至要剪切的第一行 输入Ndd 剪切N行 p向下粘贴 P向上粘贴
* 片段剪切
  * 光标移动至要剪切的=首个字母上 按 v进入可视界面 然后移动光标 再输入d剪切 p向后粘贴 P向前粘
* 剪切一个单词:
  * 移动光标至单词的第一个字母 然后按下dw  p向后粘贴 P向前粘贴
* 剪切光标位置至本行行首：
  * 光标移动至待剪切的起始位置 d0  p向后粘贴 P向前粘
* 剪切光标位置至本行行尾：
  * 光标移动至待剪切的起始位置 D p向后粘贴 P向前粘

### 查找替换

####  查找

* 想象一个关键词 在文件中查找
  * 命令模式下输入"/"在末行位置 可以输入待查找的关键词 按n寻找下一个 ，找到文件末尾 自动循环查找
* 看到一个关键词 查找在文件后续出现的位置
  * 将光标放到单词的任意字符上：
    * 按*向后查找
    * 按#向前查找

#### 替换

* 单行替换

  * 将光标放置于待替换行的任意位置，进入 末行模式

  * ```shell
    :s/printf/cout
    #/替换对象/替换成为什么
    #只能替换一行的首个 如果想替换一行的全部
    :s/append/add/g
    ```

* 通篇替换

```shell
:%s/旧字符串/新字符/g
```

* 多行替换

  * ```shell
    起始行号,末尾行号s/旧字符串/新字符串
    ```

### 分屏

* 横屏分：
  * sp：直接划分当前文件为两个屏幕
  * sp 新文件名 将两个文件在一个屏幕打开 方便俩个文件相互拷贝
* 竖平分：
  * vsp
  * vsp新文件名
* 切换 ctrl-w-w
* 退出：
  * 在哪个分屏窗口执行q ，wq就退出哪个窗口
  * wqall退出全部窗口

## vim配置

### 系统配置

* 配置文件：/etc/vim/vimrc

  * 会在每次启动时生效

  * 内容：一系列的末行命令

  * ```shelll
    " -------------------------- 基础设置 --------------------------
    set nocompatible              " 关闭vi兼容模式，开启vim专属功能
    filetype off                  " 先关闭文件类型检测
    filetype plugin indent on     " 开启文件类型检测、插件、缩进支持
    syntax enable                 " 开启语法高亮
    
    " -------------------------- 界面优化 --------------------------
    set number                    " 显示行号
    set relativenumber            " 显示相对行号（可选jfka，不习惯可以删掉）
    set cursorline                " 高亮当前行
    set showcmd                   " 右下角显示输入的命令
    set showmode                  " 左下角显示当前模式（插入/命令/可视）
    set laststatus=2              " 始终显示状态栏
    set ruler                     " 右下角显示光标位置
    set scrolloff=5               " 光标上下至少保留5行
    set sidescrolloff=5           " 光标左右至少保留5列
    set termguicolors             " 开启真彩色（终端支持的话）
    set background=dark           " 背景设为深色（可选，看终端主题）
    
    " -------------------------- 缩进与格式 --------------------------
    set tabstop=4                 " 一个tab显示为4个空格
    set shiftwidth=4              " 自动缩进的宽度
    set expandtab                 " 把tab自动替换为空格（可选，写Python建议开）
    set autoindent                " 自动缩进
    set smartindent               " 智能缩进（代码更规范）
    set smarttab                  " 智能处理tab
    set softtabstop=4             " 按退格键时删除4个空格
    
    " -------------------------- 搜索优化 --------------------------
    set hlsearch                  " 搜索结果高亮
    set incsearch                 " 边输入边搜索
    set ignorecase                " 搜索不区分大小写
    set smartcase                 " 搜索包含大写字母时自动区分大小写
    
    " -------------------------- 编辑体验 --------------------------
    set encoding=utf-8            " 文件编码设为utf-8
    set fileencodings=utf-8,gbk  " 支持打开gbk编码文件
    set wrap                      " 自动换行
    set linebreak                 " 不在单词中间换行
    set clipboard=unnamedplus     " 开启系统剪贴板支持（Linux/macOS用unnamedplus，Windows用unnamed）
    set mouse=a                   " 开启鼠标支持（点击、滚轮、选中）
    set backup                    " 开启备份（可选，建议开启防误删）
    set writebackup               " 写入前备份
    set undofile                  " 开启持久化撤销（重启vim后仍可撤销）
    set undodir=~/.vim/undo/      " 撤销文件保存路径（需要先mkdir ~/.vim/undo）
    set backupdir=~/.vim/backup/  " 备份文件保存路径（需要先mkdir ~/.vim/backup）
    set swapfile                  " 开启交换文件（防止崩溃丢失内容，建议开启）
    set splitbelow                " 水平分屏时新窗口在下方
    set splitright                " 垂直分屏时新窗口在右侧
    
    " -------------------------- 快捷键映射 --------------------------
    nnoremap <C-s> :w<CR>         " 普通模式下Ctrl+s保存
    nnoremap <C-q> :q<CR>         " 普通模式下Ctrl+q退出
    inoremap <C-s> <Esc>:w<CR>a   " 插入模式下Ctrl+s保存并回到插入模式
    nnoremap <C-h> <C-w>h         " Ctrl+h切换到左分屏
    nnoremap <C-j> <C-w>j         " Ctrl+j切换到下分屏
    nnoremap <C-k> <C-w>k         " Ctrl+k切换到上分屏
    nnoremap <C-l> <C-w>l         " Ctrl+l切换到右分屏
    ```

    

### 