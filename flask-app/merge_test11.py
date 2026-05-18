#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Manually fix and merge test11 extracted questions into preguntas.json."""
import sys, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PREGUNTAS_JSON = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\preguntas.json'
EXTRACTED_JSON = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\test11_extracted.json'

# Load data
with open(EXTRACTED_JSON, encoding='utf-8') as f:
    extracted = json.load(f)
with open(PREGUNTAS_JSON, encoding='utf-8') as f:
    existing = json.load(f)

# Questions to DISCARD (garbled beyond repair or Select TWO format)
DISCARD_IDS = {
    662,  # "launch RDS cluster" - Select TWO, 4th opt garbled
    663,  # "migration benefits" - Select TWO, garbled option
    665,  # "S3 costs" - 1st opt garbled ("nTg S3 event notifications")
    669,  # "VPC security" - Select TWO, 1st opt garbled ("TWO.) yT Groups")
    677,  # "EC2 resilience" - opts 3 and 4 are incomplete duplicates
    690,  # "Docker ECR" - Select TWO, 1st opt is "(Select TWO.)"
}

# Manual fixes for specific questions (id -> patch dict)
MANUAL_FIXES = {
    # Q654: Concierge Support Team -> Enterprise support plan (not Basic)
    654: {
        'opts': ['Business support+ plan', 'Unified Operations', 'Basic support plan', 'Enterprise support plan'],
        'c': 3,
        'exp': 'The Concierge Support Team is composed of AWS billing and account experts who specialize in working with enterprise accounts. They will quickly and efficiently assist you with billing and account inquiries. The Concierge team is exclusively available to customers with an Enterprise support plan. AWS Support offers four plans: Basic, Developer, Business, and Enterprise (plus Unified Operations and Business Support+). The Enterprise plan provides the Concierge team, a Technical Account Manager (TAM), and other premium features.',
        'd': 'D4',
    },
    # Q658: Fix garbled question text
    658: {
        'q': 'A customer needs to access a broad collection of AWS services via an intuitive, web-based user interface. Which of the following options would help the customer?',
        'd': 'D3',
    },
    # Q660: Fix truncated 4th option
    660: {
        'opts': [
            'Groups can be nested.',
            'A group can contain many users, and a user can belong to multiple groups.',
            "There's no limit to the number of groups you can have.",
            'There is a default group that automatically includes all users in the AWS account.',
        ],
        'c': 1,
    },
    # Q664: Fix duplicate options (keep 4 unique ones with correct answer)
    664: {
        'opts': [
            'AWS follows a strict decommissioning process as described in compliance procedures',
            'AWS archives the device in case customers request their data again',
            'AWS wipes the drives and sends it back to the manufacturer to procure a new one',
            'AWS simply wipes the device and disposes it',
        ],
        'c': 0,
    },
    # Q678: Correct answer should be S3 Glacier Flexible Retrieval (index 2) for long-term archival
    # Actually "occasional data retrieval in minutes" + "lifecycle policies" -> S3 with lifecycle or Glacier Flexible
    # The exp says S3 Glacier provides it - keep S3 Glacier Flexible Retrieval (idx 2) ... wait original was idx 1 (S3)?
    # Let me re-read: "lowest-cost ... retaining database backups ... occasional retrieval in minutes ... lifecycle policies"
    # S3 Glacier Flexible Retrieval retrieves in minutes (3-5 min expedited). Keep idx 2 (Glacier Flexible Retrieval) -> wrong, original said S3
    # Actually the "Hence" text said "Amazon S3" but the question asks about lowest-cost for archive...
    # Let's keep the extraction result (S3) but flag it. Actually, re-reading the exp:
    # "S3 Glacier Flexible Retrieval for archiving data that might infrequently need to be restored"
    # The question asks "can be used with Lifecycle policies to automatically move backups to the most cost-effective tier"
    # This sounds like S3 with lifecycle (not just Glacier). Keeping idx 1 (Amazon S3) seems right for lifecycle.
    # No fix needed for Q678.

    # Q680: Fix garbled question text
    680: {
        'q': 'Which type of Amazon EC2 instance is the most suitable and cost-effective if the customer will be running mission-critical workloads continuously for a year?',
    },
    # Q688: Question is fine, exp has minor garble at start but readable. Minor fix.
    688: {
        'exp': 'Amazon Polly is a cloud service that converts text into lifelike speech. You can use this service to develop applications that increase engagement. Amazon Polly supports multiple languages and includes a variety of lifelike voices, so you can build speech-enabled applications that work in multiple locations and use the ideal voice for your customers. With Amazon Polly, you only pay for the text you synthesize. You can also cache and replay Amazon Polly\'s generated speech at no additional cost.',
    },
    # Q691: Fix garbled question text
    691: {
        'q': 'An e-commerce company is modernizing its infrastructure and migrating to the cloud. The CTO chose Amazon Web Services (AWS) as the cloud provider and plans to follow the AWS Cloud Adoption Framework (CAF) methodology. Which perspective of the AWS CAF would be most beneficial for ensuring a successful migration and transformation?',
    },
    # Q693: Fix truncated 4th option
    693: {
        'opts': [
            'It automatically increases or decreases the number of instances as the demand of your application changes.',
            'It distributes incoming application traffic across multiple targets, such as Amazon EC2 instances, in multiple Availability Zones.',
            'It translates domain names into numeric IP addresses that EC2 instances use to connect to each other.',
            'It is a virtual server that allows you to run your applications in the AWS Cloud.',
        ],
        'c': 1,
    },
    # Q681: Fix repeated phrase in question
    681: {
        'q': 'What service allows you to safely store and automatically rotate database credentials for services such as Amazon RDS and Amazon Redshift, while also integrating with AWS AppConfig as a configuration source?',
    },
    # Q655: Fix domain - Well-Architected is D1 Cloud Concepts
    655: {'d': 'D1'},
    # Q667: Spot Instance pricing is D3 (EC2 service)
    667: {'d': 'D3'},
    # Q688: Polly is D3
    688: {
        'd': 'D3',
        'exp': 'Amazon Polly is a cloud service that converts text into lifelike speech. You can use this service to develop applications that increase engagement. Amazon Polly supports multiple languages and includes a variety of lifelike voices, so you can build speech-enabled applications that work in multiple locations and use the ideal voice for your customers. With Amazon Polly, you only pay for the text you synthesize. You can also cache and replay Amazon Polly\'s generated speech at no additional cost.',
    },
    # Q659: AWS Managed Services -> D3 (it's a service)
    659: {'d': 'D3'},
    # Q656: Aurora is D3 ✓
    # Q691: CAF Platform is D1 (Cloud Concepts includes CAF)
    691: {
        'q': 'An e-commerce company is modernizing its infrastructure and migrating to the cloud. The CTO chose Amazon Web Services (AWS) as the cloud provider and plans to follow the AWS Cloud Adoption Framework (CAF) methodology. Which perspective of the AWS CAF would be most beneficial for ensuring a successful technical migration?',
        'd': 'D1',
    },
    # Q673: Elasticity is D1 (Cloud Concepts)
    673: {'d': 'D1'},
}

# Apply fixes and filter
kept = []
discarded = []
fixed = []

for q in extracted:
    qid = q['id']

    if qid in DISCARD_IDS:
        discarded.append(qid)
        continue

    if qid in MANUAL_FIXES:
        patch = MANUAL_FIXES[qid]
        q.update(patch)
        fixed.append(qid)

    kept.append(q)

print(f'Kept: {len(kept)} questions')
print(f'Fixed: {len(fixed)} questions - IDs: {sorted(fixed)}')
print(f'Discarded: {len(discarded)} questions - IDs: {sorted(discarded)}')

# Re-assign IDs sequentially after existing
max_id = max(q['id'] for q in existing) if existing else 0
for i, q in enumerate(kept):
    q['id'] = max_id + i + 1

# Merge
merged = existing + kept

print(f'\nFinal question count: {len(merged)} (was {len(existing)})')
print(f'Added: {len(kept)} new questions')

# Preview fixes
print('\n--- Sample of fixed questions ---')
for q in kept[:5]:
    print(f'\nQ{q["id"]}: {q["q"][:80]}')
    for i, opt in enumerate(q['opts']):
        marker = '✓' if i == q['c'] else ' '
        print(f'  [{marker}] {opt[:70]}')
    print(f'  Domain: {q["d"]}')

# Save merged
with open(PREGUNTAS_JSON, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f'\nSaved {len(merged)} questions to preguntas.json')
