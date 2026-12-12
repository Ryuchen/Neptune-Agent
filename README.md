# Neptune-Agent

[Neptune](https://github.com/Ryuchen/Neptune/tree/python3) 的本地证据读取组件，部署在 `agent/`。需 Python 3.11+，没有第三方运行依赖。

在主仓库根目录执行 `python3 -m agent tests/example.txt`，输出文件名、字节数、SHA-256 和文件头类别。`fingerprint(path)` 分块读取，`read_events(path)` 逐条产出经大小和格式检查的 JSON 对象。拒绝符号链接、非常规文件及超限输入。

本分支不监听网络端口，不提供远程命令执行。旧实现保留在 `master`。
