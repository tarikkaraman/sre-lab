## Experiments

### Experiment: Blocking vs Async delay (queueing impact)

**Goal:** Understand how blocking vs non-blocking wait affects throughput and tail latency under concurrent load.

**Setup**
- Endpoint: `GET /?delay_ms=200`
- Load: `wrk -t2 -c50 -d10s`
- Single instance running locally

**Run A — blocking wait**
- Implementation: `time.sleep(delay_ms/1000)`
- Result (observed):
  - ~194 RPS
  - ~255ms avg latency
  - ~425ms max latency
- Interpretation:
  - Blocking sleep causes requests to queue.
  - Queueing increases average and tail latency significantly.

**Run B — non-blocking wait**
- Implementation: `await asyncio.sleep(delay_ms/1000)`
- Result (observed):
  - ~238 RPS
  - ~206ms avg latency
  - ~221ms max latency
- Interpretation:
  - Non-blocking wait reduces queueing within a single worker.
  - Tail latency (max) dropped notably, and throughput increased.

**Notes**
- The theoretical upper bound with 50 concurrency and 200ms latency is ~250 RPS.
- The gap (~238 vs ~250) is explained by overhead (framework, scheduling, syscalls, TCP stack, client load generator).
