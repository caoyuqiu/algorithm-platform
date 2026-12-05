package com.algojudge.judge.worker;

import com.algojudge.judge.service.JudgeService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.data.redis.connection.stream.MapRecord;
import org.springframework.data.redis.connection.stream.ReadOffset;
import org.springframework.data.redis.connection.stream.StreamOffset;
import org.springframework.data.redis.connection.stream.StreamReadOptions;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

import jakarta.annotation.PreDestroy;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 简单的单消费者判题循环：从 Redis Stream 读取 submissionId，交给 JudgeService。
 * 通过 submissions 状态的条件更新保证同一条消息重复消费时不会重复判题。
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class JudgeWorker implements ApplicationRunner {

    private final StringRedisTemplate redisTemplate;
    private final JudgeService judgeService;

    @Value("${algojudge.judge.queue-key:judge:submissions}")
    private String queueKey;

    @Value("${algojudge.judge.consumer-name:judge-local}")
    private String consumerName;

    private volatile boolean running = true;
    private ExecutorService executor;

    @Override
    public void run(ApplicationArguments args) {
        executor = Executors.newSingleThreadExecutor(runnable -> {
            Thread thread = new Thread(runnable, "judge-worker-" + consumerName);
            thread.setDaemon(false);
            return thread;
        });
        executor.submit(this::loop);
        log.info("判题 Worker 已启动 worker={} queue={}", consumerName, queueKey);
    }

    private void loop() {
        String lastId = "0-0";
        while (running) {
            try {
                List<MapRecord<String, Object, Object>> records = redisTemplate.opsForStream().read(
                        StreamReadOptions.empty().count(1).block(Duration.ofSeconds(2)),
                        StreamOffset.create(queueKey, ReadOffset.from(lastId))
                );
                if (records == null || records.isEmpty()) {
                    continue;
                }
                for (MapRecord<String, Object, Object> record : records) {
                    lastId = record.getId().getValue();
                    Object value = record.getValue().get("submissionId");
                    if (value == null) {
                        continue;
                    }
                    try {
                        judgeService.judge(Long.valueOf(value.toString()));
                    } catch (Exception ex) {
                        log.error("处理提交失败 record={} value={}", record.getId(), value, ex);
                    }
                }
            } catch (Exception ex) {
                if (!running) {
                    break;
                }
                log.error("判题循环异常，1 秒后重试", ex);
                try {
                    Thread.sleep(1000);
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        }
    }

    @PreDestroy
    public void shutdown() {
        running = false;
        if (executor != null) {
            executor.shutdownNow();
        }
    }
}
