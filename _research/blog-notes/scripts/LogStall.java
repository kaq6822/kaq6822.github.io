import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.*;

/** Logback 자체가 아니라 그 구조(락 안에서 쓰기 / 크기 256 큐)를 흉내 낸 모형.
 *  디스크가 2초 동안 멈췄을 때 요청 스레드가 얼마나 기다리는지 본다. */
public class LogStall {
    static volatile long stallUntil;
    static void diskWrite() throws InterruptedException {
        long left = stallUntil - System.nanoTime();
        if (left > 0) TimeUnit.NANOSECONDS.sleep(left);
    }
    interface Appender { void log() throws InterruptedException; }

    static void run(String name, String mode) throws Exception {
        ReentrantLock lock = new ReentrantLock();
        BlockingQueue<Integer> q = new ArrayBlockingQueue<>(256);
        LongAdder dropped = new LongAdder();
        Thread w = new Thread(() -> { try { while (true) { q.take(); diskWrite(); } } catch (InterruptedException e) { } });
        w.setDaemon(true); w.start();
        Appender a = switch (mode) {
            case "sync" -> () -> { lock.lock(); try { diskWrite(); } finally { lock.unlock(); } };
            case "async" -> () -> q.put(1);
            default -> () -> { if (!q.offer(1)) dropped.increment(); };
        };
        int threads = 20; long end = System.nanoTime() + 5_000_000_000L;
        stallUntil = 0;
        ConcurrentLinkedQueue<Long> lat = new ConcurrentLinkedQueue<>();
        ExecutorService ex = Executors.newFixedThreadPool(threads);
        for (int i = 0; i < threads; i++) ex.submit(() -> {
            while (System.nanoTime() < end) { long t = System.nanoTime(); a.log(); lat.add(System.nanoTime() - t); Thread.sleep(10); }
            return null; });
        Thread.sleep(1000); stallUntil = System.nanoTime() + 2_000_000_000L;
        ex.shutdown(); ex.awaitTermination(20, TimeUnit.SECONDS); w.interrupt();
        long[] s = lat.stream().mapToLong(Long::longValue).sorted().toArray();
        long over = Arrays.stream(s).filter(x -> x > 1_000_000_000L).count();
        System.out.printf("%s,%d,%.0f,%d,%d%n", name, s.length, s[s.length - 1] / 1e6, over, dropped.sum());
    }
    public static void main(String[] x) throws Exception {
        System.out.println("mode,logged,max_wait_ms,waits_over_1s,dropped");
        run("동기", "sync"); run("비동기(큐 256, 차면 대기)", "async"); run("비동기(큐 256, 차면 버림)", "drop");
    }
}
