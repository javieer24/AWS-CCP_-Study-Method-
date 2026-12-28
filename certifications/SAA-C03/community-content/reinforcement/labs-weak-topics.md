# Reinforcement Labs — Weak Topics (SAA-C03)

These 4 labs target topics identified as weak spots in SAA-C03 prep. Each lab is honestly
labeled depending on whether **Floci** (the local Docker-based AWS emulator used throughout this
project — see `certifications/CCP/CONTEXTO_PROYECTO.md`) can actually execute the underlying
behavior, or whether it can only mock the API surface without the real mechanism. Floci's known
unsupported-services list (NACLs, CloudTrail, GuardDuty, Inspector, Macie, CloudFront (limited),
Budgets, Snapshots, Organizations, Security Hub, Control Tower) is the basis for most of the
"conceptual only" calls below.

Standard Floci setup (same pattern as the rest of the project):

```bash
# Start Floci (requires Docker Desktop running)
docker run -d -p 4566:4566 -v /var/run/docker.sock:/var/run/docker.sock --name floci floci/floci:latest

# Verify
docker ps --filter "name=floci"

# All AWS CLI calls use this flag + dummy credentials
aws --endpoint-url=http://localhost:4566 <service> <command>

# ~/.aws/credentials or env vars:
# aws_access_key_id=test
# aws_secret_access_key=test
# region=us-east-1
```

---

## 1. Aurora Reader Endpoint vs. Multi-AZ Standby

### CONCEPTUAL / SOLO CUENTA AWS REAL

**Why:** Floci/LocalStack-style emulators can accept RDS/Aurora API calls (`create-db-cluster`,
`create-db-instance`, `failover-db-cluster`, etc.) and return mocked responses, but there is no
real underlying MySQL/PostgreSQL replication engine, no real storage layer shared across AZs, and
no real network-level failover. A "reader endpoint" created this way resolves to nothing that
behaves like Aurora's actual reader-endpoint load balancing, and `failover-db-cluster` will not
actually promote a replica or cause a connection interruption you can observe. Running this lab
against Floci would produce a false sense of validation. Do not treat a passing emulator CLI call
as proof the architecture is understood.

### Objective

Understand the difference between an Aurora **cluster (writer) endpoint**, the **reader
endpoint** (load-balances across Aurora Replicas, read-only), and **Multi-AZ RDS standby**
(passive failover target, not used for reads).

### Services Used

Aurora (MySQL-compatible), real AWS account only.

### Expected Cost Range

Aurora clusters are not Free-Tier-eligible in the same way as single-AZ RDS; even `db.t3.medium`
instances billed by the hour add up quickly with 2+ instances. Budget for a short-lived lab
(under 1 hour) and destroy immediately after, or do this lab entirely on paper / AWS Console
screenshots without provisioning.

### Step-by-Step Instructions (real AWS account)

1. Create an Aurora cluster with 1 writer instance and 1 reader (Aurora Replica) instance.
2. Note the three endpoints AWS gives you: **cluster endpoint** (writer), **reader endpoint**
   (replicas), and individual **instance endpoints**.
3. Connect a client to the reader endpoint and run a `SELECT`; confirm `INSERT`/`UPDATE` fails
   (read-only).
4. Trigger a manual failover: `aws rds failover-db-cluster --db-cluster-identifier <id>`.
5. Observe that the cluster (writer) endpoint now points at the former replica — Aurora does
   this via DNS re-pointing, not a floating IP — and reconnect time is typically under 30 seconds.
6. Compare with a separate RDS (non-Aurora) Multi-AZ instance: there is no reader endpoint at
   all; the standby is not reachable for reads, and failover similarly re-points a single DNS
   endpoint.
7. Destroy both clusters/instances immediately after observing the behavior.

### Validation

- You can state which endpoint changes meaning after failover and which doesn't.
- You can state that RDS Multi-AZ standby is never used for read traffic, while Aurora read
  replicas are.

### Exam Takeaway

Aurora reader endpoint = load-balanced reads across replicas, always available even with 0
extra replicas provisioned beyond the writer. RDS Multi-AZ standby = passive, same data, no read
access, used purely for failover. This distinction cannot be meaningfully exercised in Floci —
treat it as a memorization/diagram topic, not a hands-on one.

---

## 2. SQS FIFO MessageGroupId vs. Kinesis Partition Key

### RUNNABLE EN FLOCI

**Why:** SQS and Kinesis are two of the most completely emulated services in LocalStack-family
tools including Floci — queue/stream creation, message/record storage, and read-back ordering
behavior are implemented locally (not just mocked responses), so this lab produces real,
observable ordering behavior.

### Objective

Show that SQS FIFO ordering is scoped **per `MessageGroupId`**, while Kinesis ordering is scoped
**per shard**, determined by the hash of the **partition key**.

### Services Used

SQS (FIFO queue), Kinesis (Data Stream) — both via Floci.

### Expected Cost Range

$0 — runs entirely against Floci on `localhost:4566`, no real AWS account charged.

### Part A — SQS FIFO Lab

1. Create a FIFO queue (name must end in `.fifo`):

   ```bash
   aws --endpoint-url=http://localhost:4566 sqs create-queue \
     --queue-name orders.fifo \
     --attributes FifoQueue=true,ContentBasedDeduplication=true
   ```

2. Grab the queue URL:

   ```bash
   aws --endpoint-url=http://localhost:4566 sqs get-queue-url --queue-name orders.fifo
   ```

3. Send messages with two different `MessageGroupId` values, interleaved:

   ```bash
   QUEUE_URL=http://localhost:4566/000000000000/orders.fifo

   aws --endpoint-url=http://localhost:4566 sqs send-message \
     --queue-url $QUEUE_URL --message-body "order-A-1" --message-group-id customerA

   aws --endpoint-url=http://localhost:4566 sqs send-message \
     --queue-url $QUEUE_URL --message-body "order-B-1" --message-group-id customerB

   aws --endpoint-url=http://localhost:4566 sqs send-message \
     --queue-url $QUEUE_URL --message-body "order-A-2" --message-group-id customerA

   aws --endpoint-url=http://localhost:4566 sqs send-message \
     --queue-url $QUEUE_URL --message-body "order-B-2" --message-group-id customerB
   ```

4. Receive messages repeatedly (one or a few at a time):

   ```bash
   aws --endpoint-url=http://localhost:4566 sqs receive-message \
     --queue-url $QUEUE_URL --max-number-of-messages 10
   ```

5. Observe: within `customerA`, `order-A-1` is always delivered before `order-A-2`. Within
   `customerB`, `order-B-1` before `order-B-2`. But `customerA` and `customerB` messages can
   interleave with each other — ordering is **not global across the whole queue**, only within
   each group ID.
6. Delete each message after processing (`sqs delete-message`) to confirm normal FIFO flow.

### Part B — Kinesis Lab

1. Create a stream with 2 shards:

   ```bash
   aws --endpoint-url=http://localhost:4566 kinesis create-stream \
     --stream-name orders-stream --shard-count 2
   ```

2. Confirm shard IDs:

   ```bash
   aws --endpoint-url=http://localhost:4566 kinesis describe-stream --stream-name orders-stream
   ```

3. Put records with different partition keys (the partition key is hashed to pick a shard):

   ```bash
   aws --endpoint-url=http://localhost:4566 kinesis put-record \
     --stream-name orders-stream --data "order-A-1" --partition-key customerA

   aws --endpoint-url=http://localhost:4566 kinesis put-record \
     --stream-name orders-stream --data "order-A-2" --partition-key customerA

   aws --endpoint-url=http://localhost:4566 kinesis put-record \
     --stream-name orders-stream --data "order-B-1" --partition-key customerB
   ```

4. Get a shard iterator and read records back, per shard:

   ```bash
   SHARD_ITERATOR=$(aws --endpoint-url=http://localhost:4566 kinesis get-shard-iterator \
     --stream-name orders-stream --shard-id shardId-000000000000 \
     --shard-iterator-type TRIM_HORIZON --query 'ShardIterator' --output text)

   aws --endpoint-url=http://localhost:4566 kinesis get-records --shard-iterator $SHARD_ITERATOR
   ```

5. Repeat for the second shard ID. Observe: all records with partition key `customerA` land in
   the same shard, in the exact order they were put (`order-A-1` before `order-A-2`). Records
   from a different partition key may land in a different shard, and there is no ordering
   guarantee *between* shards.

### Validation

- SQS FIFO: order preserved per `MessageGroupId`, not globally.
- Kinesis: order preserved per shard (determined by partition key hash), not globally.
- You can explain that Kinesis consumers pull per-shard (via shard iterator), while SQS FIFO
  consumers pull from one queue URL and rely on the group ID for ordering context.

### Cleanup

```bash
aws --endpoint-url=http://localhost:4566 sqs delete-queue --queue-url $QUEUE_URL
aws --endpoint-url=http://localhost:4566 kinesis delete-stream --stream-name orders-stream
```

(Floci state is local and disposable anyway — stopping the container is also sufficient:
`docker rm -f floci`.)

### Exam Takeaway

SQS FIFO = ordering unit is the **group ID** (one logical queue "lane" per group). Kinesis =
ordering unit is the **shard** (determined by the partition key's hash). This is one of the most
testable "sounds similar but isn't" pairs on the SAA-C03 exam, and it is fully exercisable
locally.

---

## 3. API Gateway Resource Policies (IP Conditions)

### CONCEPTUAL / SOLO CUENTA AWS REAL

**Why:** API Gateway resource policies (IAM-style JSON policies attached to a REST API that can
restrict access by source IP, VPC endpoint, or AWS account) are a feature that, in LocalStack's
tiering, has historically lived behind the **Pro** (paid) tier rather than the free Community
edition that tools like Floci build on. Even where the base `apigateway` service is emulated for
free, resource-policy enforcement (actually evaluating `aws:SourceIp` conditions on inbound
requests) is not reliably present in the free/community layer. Rather than claim a lab "works"
when it may silently no-op (API created, policy attached, but enforcement never actually blocks
a request), this topic is marked conceptual-only. If you want to verify this yourself against the
exact Floci build in use, attach the policy and deliberately test from a disallowed IP; if the
request is NOT blocked, treat that as confirmation the enforcement is not emulated.

### Objective

Understand how to restrict an API Gateway REST API to specific source IPs/CIDRs using a resource
policy, without relying on IAM auth or a Lambda authorizer.

### Services Used

API Gateway (REST API), real AWS account.

### Expected Cost Range

Within Free Tier limits for a handful of test calls (1M free requests/month in year 1); outside
Free Tier, cost is negligible for a short lab.

### Step-by-Step Instructions (real AWS account)

1. Create a REST API with a simple `GET /ping` method backed by a Lambda or Mock integration.
2. Deploy to a stage and confirm it is publicly reachable.
3. Attach a resource policy denying all source IPs except your own public IP/CIDR:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       { "Effect": "Deny", "Principal": "*", "Action": "execute-api:Invoke", "Resource": "arn:aws:execute-api:*:*:*", "Condition": { "NotIpAddress": { "aws:SourceIp": "YOUR.IP.ADD/32" } } },
       { "Effect": "Allow", "Principal": "*", "Action": "execute-api:Invoke", "Resource": "arn:aws:execute-api:*:*:*" }
     ]
   }
   ```
4. Call the endpoint from your own IP — should succeed.
5. Call it via a different network (mobile hotspot, VPN, or a quick curl from a Cloud9/EC2
   instance in a different IP range) — should return `403 Forbidden`.
6. Delete the API when done.

### Validation

- Request from the allowed IP succeeds; request from any other IP is denied with 403.

### Exam Takeaway

Resource policies restrict *who can invoke the API at all* (network/account/VPC level), separate
from and evaluated alongside IAM authorization and Lambda authorizers. This is a real-AWS-only
exercise for local validation purposes — Floci's free tier does not reliably enforce it.

---

## 4. SCPs vs. IAM Root Account Lockdown

### CONCEPTUAL / SOLO CUENTA AWS REAL

**Why:** AWS Organizations, and Service Control Policies specifically, are explicitly listed as
**not supported** in Floci per this project's own documented list of unsupported services
(`certifications/CCP/CONTEXTO_PROYECTO.md`, "Servicios NO soportados en Floci": ...
**Organizations**...). There is no local emulation of an Organizations management account, OU
hierarchy, or SCP policy evaluation, so there is nothing to run here. This is a
concepts/diagram-only topic in this project, same as Control Tower and Security Hub.

### Objective

Distinguish between **SCPs** (preventive guardrails applied at the Organizations/OU level,
affect all principals including the root user of member accounts, but do NOT grant permissions
by themselves — they only set the maximum boundary) and **root account lockdown practices**
(MFA on root, no access keys on root, root used only for a short list of tasks that require it).

### Services Used

AWS Organizations + IAM, real AWS account (management account of an Organization) only.

### Expected Cost Range

$0 — Organizations and SCPs have no direct cost.

### Conceptual Walkthrough (no Floci equivalent — do this as a documented exercise / diagram)

1. In a real Organization, create an OU "Sandbox" and attach an SCP that denies
   `ec2:RunInstances` for anything other than `t3.micro` / `t2.micro`.
2. Note that this SCP applies even to the **root user** of every account inside that OU — SCPs
   are the one control that constrains root.
3. Separately, in each member account, root lockdown means: enable MFA on the root user, remove
   any root access keys, do not use root for day-to-day work, and keep root isolated for the
   handful of tasks that require it (closing the account, certain billing changes, etc.).
4. Key distinction to memorize: an SCP with only "Allow *" attached changes nothing (it does not
   grant anything); an SCP is a filter on top of whatever IAM policies already allow. Root
   lockdown is an operational/account-level hygiene practice, not a policy-evaluation mechanism.
5. There is no CLI sequence to run against Floci for this — `aws organizations create-policy`
   and similar calls either fail or are not meaningfully emulated, so don't attempt to "prove"
   this one locally.

### Validation

N/A (no runnable lab). Self-check: can you state why an SCP denying `iam:*` on an OU would still
let an admin inside that OU view resources, but never modify IAM, even as root? If yes, the
concept is understood.

### Exam Takeaway

SCPs = guardrails, affect root, never grant permissions. Root lockdown = account hygiene
(MFA + no keys + minimal use). Both are AWS-Organizations-account-only topics with no Floci
equivalent — treat as read/diagram/flashcard material, not a CLI lab.

---

## Summary Table

| # | Topic | Status |
|---|-------|--------|
| 1 | Aurora reader endpoint vs Multi-AZ standby | CONCEPTUAL / real AWS account only |
| 2 | SQS FIFO MessageGroupId vs Kinesis partition key | **RUNNABLE EN FLOCI** |
| 3 | API Gateway resource policies (IP conditions) | CONCEPTUAL / real AWS account only |
| 4 | SCPs vs IAM root lockdown | CONCEPTUAL / real AWS account only (Organizations not supported in Floci) |
