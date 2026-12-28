# Quick Guide

## Decision Table

| Requirement or distinction | Appropriate choice | Limitation to remember |
|---|---|---|
| Ordered processing per entity with managed concurrency | SQS FIFO queue with a distinct `MessageGroupId` per entity (e.g., per customer or order). | Ordering is guaranteed only within a single message group. Messages across different group IDs can be processed in parallel and in any relative order; within one group, only one message is being processed by a consumer at a time (unless high-throughput FIFO batching is enabled). |
| Scaling consumer parallelism in SQS FIFO | Use more distinct `MessageGroupId` values, not more consumers against one group. | A single group ID cannot be processed faster by adding consumers; it inherently serializes within the group. Parallelism scales with the number of active group IDs. |
| High-throughput streaming with ordered per-key processing | Kinesis Data Streams with a stable partition key per entity. | Partition key maps to a shard via hashing; ordering is guaranteed only within that shard for that key. Changing shard count (resharding) can affect key-to-shard mapping and requires planning. |
| Multiple independent consumers reading the same data | Kinesis Data Streams (consumers can replay and fan out via the Kinesis Client Library or enhanced fan-out). | SQS messages are deleted after successful processing by (normally) one consumer; SQS is not designed for multiple independent readers replaying the same message. |
| Need to increase streaming throughput | Increase shard count (resharding) in Kinesis. | Resharding is an explicit operation (split/merge) and is not instantaneous; it does not auto-scale like SQS does for queue depth. |
| Simple decoupling without replay or multi-consumer fan-out needs | SQS (Standard or FIFO depending on ordering needs). | SQS is simpler to operate (no shard management) but lacks built-in replay and multi-consumer fan-out semantics that Kinesis provides. |

## Recurring Pitfalls

- **Assuming SQS FIFO with one group ID scales processing throughput:** A single `MessageGroupId` serializes delivery; exam scenarios needing per-customer concurrency require multiple group IDs, not more consumers on the same group.
- **Confusing partition key with message group ID:** They solve a similar ordering problem in different services with different mechanics—Kinesis ordering is per-shard (determined by partition key hashing), SQS FIFO ordering is per-group-id, independent of any partitioning infrastructure.
- **Picking Kinesis when the real need is just ordered queuing:** If there is no requirement for replay, multiple independent consumer applications, or very high aggregate throughput, Kinesis adds operational complexity (shards, retention, fan-out) that SQS FIFO avoids.
- **Picking SQS when multiple applications must independently consume the same stream:** SQS messages are consumed and removed; this is not a substitute for Kinesis's multi-consumer replay model.

## AWS References

[Amazon SQS FIFO queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues.html), [Message grouping and ordering (FIFO)](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagegroupid-property.html), [Amazon Kinesis Data Streams key concepts](https://docs.aws.amazon.com/streams/latest/dev/key-concepts.html), [Resharding a stream](https://docs.aws.amazon.com/streams/latest/dev/kinesis-using-sdk-java-resharding.html).
