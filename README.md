# HKTE

A beginner-friendly command-line todo list written in Python. Tasks are stored
in a local JSON file; no extra packages or account are required.

## Requirements

- Python 3.10 or later

On Windows, use `py` instead of `python` in the commands below if `python` is
not on your PATH.

## Usage

```shell
python todo.py add "Buy milk"
python todo.py list
python todo.py done 1
python todo.py delete 1
```

By default, tasks are saved in `~/.todo-list.json`. To use another file, pass
`--file` before the command:

```shell
python todo.py --file tasks.json add "Read a book"
python todo.py --file tasks.json list
```

Run the tests with:

```shell
python -m unittest
```

## 中文说明

这是一个适合初学者的 Python 命令行待办清单，无需安装第三方依赖。
任务保存在本地 JSON 文件中。

```shell
python todo.py add "买牛奶"
python todo.py list
python todo.py done 1
python todo.py delete 1
```

默认数据文件为用户目录下的 `.todo-list.json`。可以使用 `--file` 指定其他
文件，并通过 `python -m unittest` 运行测试。
如果 Windows 上 `python` 命令不可用，可将示例中的 `python` 替换为 `py`。

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
