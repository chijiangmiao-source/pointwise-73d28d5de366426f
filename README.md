# 盲检波形卷

从根目录运行 `python3 -B -m blindstore.demo` 可观察两次业务的写盘记录、半页暂停时的读点以及断电后的复核。`python3 -B -m blindstore.incident` 单独检查签收和整理的写迹。`.pointwise-runtime.json` 登记运行参数，verify 运行整个测试目录。Python 3.9 及以上，使用支持定位文件读写和进程信号的文件系统。

`initialize(directory, waves)` 新装一盘，已有卷可再次打开。`Volume(directory, observer=None, hook=None)` 是单柜单进程实例，支持采录线程、整理线程和复核线程。`record(key, wave)` 返回表示本次补采已签收。`point().read(key)` 交出 `(bytes, 峰峰值)`，`point().raw(key)` 仅取原字节。每拍由采录方发起一次补采，整理方有一次 `compact()` 服务机会，其中一次整理的后半段可以跨过下一次补采签收。`compact()` 处理这一拍的整理工作。使用 `with Volume(...) as v` 管理打开的盘。

盘柜只有 `volume.bin` 一块介质。盘地址从文件第一个字节起算。维修观测器接收实际写入的 `(字节地址, 实写字节数)`，包含确认、回收及冷开续办。所有持久写经盘柜设备完成。读盘、夹具通信和初装不计入补采写量。故障探头在 `confirm` 或 `fold` 业务写入的 `half`、`durable` 时刻被调用，此时对应的实写已经同步，调用者尚未得到返回。夹具以相同的业务屏障顺序对照两个卷盘。介质保留已同步字节，未写部分保持原状。强停时舍弃进程内的全部对象。
