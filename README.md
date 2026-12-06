# nc-renumber

按起始值与步长重排 Fanuc 风格 NC 文本中的 N 序号；可选去掉注释。

Renumber N-codes in a Fanuc-style NC text file (optional comment strip).

## Features / 功能

- 设定起始 N 与增量（默认 10, 10）
- 已有行首 N 则替换，没有则补上
- 可选去掉 `(...)` 与 `;...` 注释

## Limits / 局限

**不**校验程序，**不**保证可上机。仅做文本重写。  
Does **not** validate G-code or make a program machine-ready. Text rewrite only.

示例文件为合成演示，不是真实生产程序。  
The example file is synthetic/demo, not a real production program.

## Requirements / 依赖

Python 3.9+ (stdlib only).

## Usage / 用法

```bash
python3 nc_renumber.py examples/synthetic_demo.nc
python3 nc_renumber.py examples/synthetic_demo.nc -o out.nc --start 10 --increment 10
python3 nc_renumber.py examples/synthetic_demo.nc --strip-comments
```

## Tests / 测试

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 Steven Yu
