# 接线班巡检卡

站端以一班一个目录保存已签收的接线。一个当班进程持有 Station，各线程可以分别办理签收、开读点和交卡。接班进程在原进程退出后打开同一目录。

```python
from board.station import Station
from board.reader import Reader

station = Station(directory)
version = station.accept([(20, 1, 2), (21, 1, 2)])
point = station.point()
station.compact()
card = station.issue()
result = Reader(card).route(1, 2, 20)
```

每行依次是实物线号、端子、端子。每个非空批整批签收并取得递增版次，空班版次为0。point() 返回固定读点，读点与 Reader 均可用 revision 查看版次，route(start, end, removed=None) 返回按行走顺序排列的线号列表，断路返回 None。允许多条通路，交出其中任一合法路线即可。issue() 返回最近一次完成交卡的全部 bytes。未交第一张卡时领到空班卡。

compact(hook=None) 的观测回调接收字符串。half 表示新卡第一页的前256字节已经写出并同步，后半页尚未写入。settled 表示新卷已经持久发布，调用尚未返回。读点、签收和领卡可在不同线程办理。

从仓库根目录执行 `python3 -m circuitcard_demo` 可看领卡、隔离和两次停机接班的实际读数。`python3 -m incident` 单独检查报修的四线班次。完整回归用 `python3 -m unittest discover -s tests -v`。运行清单将这两个用途分别登记在 demo 和 verify，setup 为空。样例班保存在 samples/shift.json。
