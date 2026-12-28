# Quick Guide

## Decision Table

| Requirement or distinction | Appropriate choice | Limitation to remember |
|---|---|---|
| Read scaling for an Aurora cluster | Connect reads through the cluster reader endpoint, which load-balances across Aurora Replicas. | The reader endpoint does not guarantee an even split across replicas; connection-level load balancing is approximate, and replica lag is asynchronous but typically low because replicas share the same distributed storage volume. |
| Aurora has no classic "standby" | There is no separate standby instance in Aurora; every Aurora Replica is both a failover target and readable. | Aurora storage is replicated 6 ways across 3 AZs at the storage layer, independent of how many compute replicas exist. Up to 15 Aurora Replicas are supported per cluster. |
| RDS (non-Aurora) Multi-AZ for HA only | Enable Multi-AZ deployment; the standby is a synchronous replica used only for failover. | The Multi-AZ standby is not readable and cannot serve read traffic. It exists purely for automatic failover, typically completing in 60-120 seconds. |
| RDS (non-Aurora) read scaling | Create RDS Read Replicas (within or across Regions). | Read replicas use asynchronous replication and can lag; they are a separate feature from Multi-AZ and must be provisioned explicitly for read scaling. |
| Fast, predictable Aurora failover | Promote an existing Aurora Replica (if present) to writer. | Failover is fastest when at least one Aurora Replica exists; AWS documents typical failover under 30 seconds. With zero replicas, Aurora must create a new instance first, which takes longer. |
| HA requirement with no read-scaling need | RDS Multi-AZ (non-Aurora) satisfies HA alone without extra readable capacity. | Choosing Multi-AZ does not add read throughput; do not conflate "highly available" with "read-scaled." |

## Recurring Pitfalls

- **Confusing Aurora Replicas with an RDS Multi-AZ standby:** An Aurora Replica is independently readable; an RDS Multi-AZ standby is not. These are different mechanisms, not the same feature under different names.
- **Assuming Aurora needs Multi-AZ configured separately for HA:** Aurora's storage layer is already replicated across 3 AZs; HA comes from the distributed storage design plus having at least one Aurora Replica for fast failover, not from a Multi-AZ toggle.
- **Treating Aurora Replica lag like RDS Read Replica lag:** Aurora Replica lag is usually sub-10ms because replicas read from the same shared cluster volume; RDS Read Replica lag depends on binlog-style replication and can be materially higher.
- **Pointing an application directly at an instance endpoint for read scaling:** Bypassing the reader endpoint and hardcoding a specific replica's instance endpoint defeats load balancing and breaks automatically when that replica is replaced.

## AWS References

[Amazon Aurora replication](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html), [Aurora connection management (endpoints)](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html), [RDS Multi-AZ deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html), [Working with RDS Read Replicas](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html).
