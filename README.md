# FileSearch文件搜索助手

FileSearch是一个基于Python 3与PySide6开发的轻量级本地文件搜索工具，支持中文名称、拼音全拼、首字母的搜索方式以及按照文件格式筛选，可同时查找多个目录下的文件。

## 主要功能

* 多种查找方式：使用文件名的中文名称、拼音全拼、拼音首字母进行搜索，也可按照文件格式筛选
* 可查找多个目录：支持扫描不同目录下的文件，可新增或删除目录
* 本地索引管理 ：将扫描结果保存为JSON索引，可自定义索引保存位置，程序启动时自动加载已有索引
* 快捷操作：双击打开搜索到的文件，右键菜单可直达文件所在位置、复制文件地址
* 图形界面：基于PySide6构建桌面图形界面，提供简洁直观的操作体验

## 项目结构

```
FileSearch/
├── src/
│   ├── main.py   
│   ├── FileSearch.spec  
│   ├── gui/
│   │   └── window.py   
│   └── core/
│       ├── models.py   
│       ├── scanner.py  
│       ├── search.py   
│       ├── indexer.py  
│       └── pinyin_helper.py  
├── app.ico         
├── icon.py       
├── README.md       
└── .gitignore
```

## 如何安装

### 直接安装程序：

（链接）

### 从源码开始构建程序：

本项目使用Python 3.14.6

1.克隆项目

```Shell
git clone https://
```

2.安装依赖

```Shell
python -m pip install -r requirements.txt
```

3.进入src目录

```Shell
cd src
```

4.执行打包命令

```Shell
python -m PyInstaller --noconfirm --clean FileSearch.spec
```

打包完成后，可到src/dist/FileSearch/目录下找到生成的程序
