import multiprocessing as mp
import signal
from tempfile import TemporaryDirectory
from threading import Thread
from . import Volume, initialize
from .audit import written
from .gate import Gate
from .samples import OLD, NEW, NEXT, initial
from .trace import Trace


def _station(root, key, operation, moment, pipe):
    trace = Trace()
    gate = Gate(operation, moment)
    try:
        with Volume(root, trace, gate) as vol:
            old = vol.point()
            if operation == 'fold':
                vol.record(key, OLD)
                action = vol.compact
            else:
                action = lambda: vol.record(key, NEW)
            worker = Thread(target=action, daemon=True)
            worker.start()
            if not gate.reached.wait(20):
                raise TimeoutError('未到达实写屏障')
            boundary = trace.mark()
            if operation == 'fold':
                vol.record(key, NEW)
            before = old.read(key)
            after = vol.point().read(key)
            pipe.send(('stopped', trace.since(), boundary, before, after))
            gate.resume.wait()
    except BaseException as exc:
        pipe.send(('error', repr(exc)))
    finally:
        pipe.close()


def run_case(operation, moment, key=37):
    with TemporaryDirectory() as root:
        initialize(root, initial())
        ctx = mp.get_context('spawn')
        recv, send = ctx.Pipe(duplex=False)
        proc = ctx.Process(target=_station, args=(root, key, operation, moment, send))
        proc.start()
        send.close()
        try:
            if not recv.poll(40):
                raise TimeoutError('签收或故障屏障超时')
            result = recv.recv()
            if result[0] != 'stopped':
                raise RuntimeError(result)
            proc.kill()
            proc.join(10)
            if proc.exitcode != -signal.SIGKILL:
                raise RuntimeError(f'未观测到预期强停，exitcode={proc.exitcode}')
        finally:
            recv.close()
            if proc.is_alive():
                proc.kill()
                proc.join(10)
            if not proc.is_alive():
                proc.close()
        _, prefix, cut, before, after = result
        if before != (OLD, 11):
            raise AssertionError('停读中的旧点已串版')
        if operation == 'fold' and after != (NEW, 21):
            raise AssertionError('后台尚未放行，新点未见签收')
        if max(written(prefix[:cut]), written(prefix[cut:])) > 32768:
            raise AssertionError('停写节拍超额')
        trace = Trace()
        with Volume(root, trace) as vol:
            cold = vol.point().read(key)
            expected = (OLD, 11) if (operation, moment) == ('confirm', 'half') else (NEW, 21)
            if cold != expected:
                raise AssertionError(f'重开峰峰值={cold[1]}，应为{expected[1]}，整页匹配={cold[0] == expected[0]}')
            next_tick = trace.mark()
            vol.record(19, NEXT)
            vol.compact()
        initialize(root, initial())
        with Volume(root, trace) as vol:
            if vol.point().read(key) != expected or vol.point().read(19) != (NEXT, 40):
                raise AssertionError('续办后再次开卷读回有误')
        tail = trace.since()
        last_tick = prefix[cut:] if operation == 'fold' else prefix
        if written(last_tick) + written(tail[:next_tick]) > 32768 or written(tail[next_tick:]) > 32768:
            raise AssertionError('重开续办写量超额')
        return before, after, cold, prefix + tail
