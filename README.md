# Neptune Agent · 输入与文件指纹

[Neptune](https://github.com/Ryuchen/Neptune) 的 `agent/` 负责把本地文件交给后续分析。它处理普通文件和 UTF-8 JSONL，无需在客户机部署服务，也没有网络监听端口。

## 核对一个已知输入

使用 Python 3.11+，在递归检出的 Neptune 根目录运行 `python3 -m agent tests/example.txt`。随附样例应当得到以下字段。

```json
{
  "name": "example.txt",
  "bytes": 53,
  "sha256": "06a893c37f3e1d0adcadea5beddab4edc299d441ef63dc9a9626fa1c7d14f8cf",
  "magic": "unknown"
}
```

`unknown` 表示文件头没有匹配已知类别。摘要与大小仍然可用。即使只改动末尾换行，SHA-256 也会变化。

## 两个独立接口

- [fingerprint](__init__.py) 分块读取普通文件，返回名称、大小、SHA-256 和文件头类别。文件上限为 512 MiB。
- `read_events(path)` 按行读取 JSON 对象，限制日志大小、行长度和事件数量。时间和事件类型由 [Analyzer](https://github.com/Ryuchen/Neptune-Analyzer) 解释。

如果输入被拒绝，请先检查是否为符号链接、是否超过上限或在读取中被修改。保留原始材料，在单独副本上检查编码和换行。
