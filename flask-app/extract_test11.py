#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract questions from Randomized Test 11 PDF (Tutorials Dojo) into preguntas.json format."""
import sys
import json
import re
import pdfplumber

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo11.pdf'
PREGUNTAS_JSON = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\preguntas.json'

NOISE_WORDS = {
    'javier-monjes', 'Answered', 'Review', 'Course', 'Back', 'to',
    'RANDOMIZED', 'TEST', 'Topic', 'Progress', 'Complete',
    'Practitioner', 'Practice', 'CLF-C02', '2026', '23%', '10,', 'April',
    'activity', 'Last', 'TIMED', 'MODE', 'View', 'All', 'Questions',
    'Restart', 'Quiz', 'Your', '1', 'de', '174', 'p.', 'm.', '14/05/2026,',
    '3:44',
}

DOMAIN_KEYWORDS = {
    'D1': [
        'cloud concept', 'cloud benefit', 'advantage', 'well-architected',
        'migration', 'hybrid', 'shared responsibility', 'cap-ex', 'opex', 'capex',
        'economies of scale', 'global infrastructure', 'region', 'availability zone',
        'edge location', 'iaas', 'paas', 'saas', 'caf', 'adoption framework',
        'total cost of ownership', 'tco', 'elasticity', 'agility', 'scalab',
        'high availability', 'fault toleran', 'disaster recovery', 'pay-as-you-go',
        'six advantages', '6 advantages', 'cloud economics',
    ],
    'D2': [
        'iam', 'identity', 'access management', 'mfa', 'multi-factor',
        'encryption', 'kms', 'key management', 'shield', 'waf', 'firewall',
        'security group', 'nacl', 'network acl', 'guardduty', 'inspector',
        'macie', 'artifact', 'compliance', 'audit', 'cloudtrail', 'config',
        'detective', 'security hub', 'certificate manager', 'acm',
        'secret', 'parameter store', 'cognito', 'sso', 'single sign',
        'penetration test', 'vulnerability', 'least privilege',
    ],
    'D3': [
        'ec2', 'lambda', 's3', 'rds', 'dynamodb', 'vpc', 'route 53',
        'cloudfront', 'elastic', 'ecs', 'eks', 'fargate', 'beanstalk',
        'cloudwatch', 'sns', 'sqs', 'api gateway', 'step functions',
        'kinesis', 'redshift', 'athena', 'glue', 'emr', 'sage', 'rekognition',
        'auto scaling', 'load balanc', 'elb', 'alb', 'nlb', 'storage',
        'glacier', 'ebs', 'efs', 'fsx', 'backup', 'database', 'aurora',
        'elasticache', 'memcached', 'redis', 'direct connect', 'vpn',
        'transit gateway', 'placement group', 'spot instance', 'reserved',
        'savings plan', 'compute', 'serverless', 'container', 'kubernetes',
        'cloudformation', 'cdk', 'sam', 'codecommit', 'codepipeline',
        'codedeploy', 'codestar', 'x-ray', 'systems manager', 'ssm',
    ],
    'D4': [
        'billing', 'pricing', 'cost', 'budget', 'support plan',
        'enterprise support', 'business support', 'developer support',
        'basic support', 'concierge', 'trusted advisor', 'cost explorer',
        'cost and usage report', 'cur', 'free tier', 'on-demand',
        'reserved instance', 'savings plan', 'spot price', 'invoice',
        'consolidated billing', 'organization', 'control tower',
        'marketplace', 'pricing calculator', 'total cost',
    ],
}


def assign_domain(text):
    """Assign CCP domain based on keywords in question+explanation."""
    text_lower = text.lower()
    scores = {d: 0 for d in DOMAIN_KEYWORDS}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        for kw in keywords:
            if kw in text_lower:
                scores[domain] += 1
    best = max(scores, key=lambda d: scores[d])
    return best if scores[best] > 0 else 'D3'


NOISE_PATTERNS = re.compile(
    r'^(14/\d{2}/\d{4},|3:\d{2}|p\.|m\.|de|174|Exam$|Exama$|\d+ de \d+)$'
)


def extract_main_lines(pdf_path):
    """Extract only main content lines (x0 >= 257) from all pages, excluding known noise regions."""
    all_lines = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_idx, page in enumerate(pdf.pages):
            words = page.extract_words()
            main_words = []
            for w in words:
                # Skip left sidebar (x0 < 257 catches the "Exam (Randomized T" at x0=252.9)
                if w['x0'] < 257:
                    continue
                # Skip header URL line (top < 3)
                if w['top'] < 3:
                    continue
                # Skip page footer timestamp area (top > 595, page height ~612)
                if w['top'] > 595:
                    continue
                # Skip the fixed sidebar nav item "Exam (Randomized..." at top≈363.9
                if 355 < w['top'] < 375 and w['x0'] < 310:
                    continue
                # Skip checkmarks
                if w['text'] in ('✔', '✗', '✓'):
                    continue
                # Skip tutorialsdojo URLs and user info
                if 'tutorialsdojo.com' in w['text'] or 'portal.' in w['text']:
                    continue
                if w['text'] == 'javier-monjes':
                    continue
                # Skip https:// URLs
                if w['text'].startswith('https://') or w['text'].startswith('http://'):
                    continue
                # Skip short noise tokens
                if NOISE_PATTERNS.match(w['text']):
                    continue
                main_words.append(w)

            # Group words into lines by top coordinate (±2px tolerance)
            lines_dict = {}
            for w in main_words:
                # Round top to nearest 2 to group nearby words
                key = round(w['top'] / 2) * 2
                if key not in lines_dict:
                    lines_dict[key] = []
                lines_dict[key].append(w)

            for top_key in sorted(lines_dict.keys()):
                line_words = sorted(lines_dict[top_key], key=lambda w: w['x0'])
                line_text = ' '.join(w['text'] for w in line_words).strip()
                if line_text:
                    all_lines.append(line_text)

    return all_lines


def parse_questions(lines):
    """Parse extracted lines into question objects."""
    full_text = '\n'.join(lines)

    # Find all question blocks: "N. QUESTION" pattern
    # Questions are numbered 1-65
    q_pattern = re.compile(r'(\d+)\.\s+QUESTION\b', re.MULTILINE)
    matches = list(q_pattern.finditer(full_text))

    questions = []
    for i, match in enumerate(matches):
        q_num = int(match.group(1))
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)
        block = full_text[start:end].strip()

        q = parse_block(q_num, block)
        if q:
            questions.append(q)

    return questions


def parse_block(q_num, block):
    """Parse a single question block."""
    # Split into lines for analysis
    lines = [l.strip() for l in block.split('\n') if l.strip()]

    # Find "Correct" or "Incorrect" position
    verdict_idx = None
    verdict = None
    for i, line in enumerate(lines):
        if line in ('Correct', 'Incorrect'):
            verdict_idx = i
            verdict = line
            break

    if verdict_idx is None:
        # Try partial match
        for i, line in enumerate(lines):
            if line.startswith('Correct') or line.startswith('Incorrect'):
                verdict_idx = i
                verdict = 'Correct' if line.startswith('Correct') else 'Incorrect'
                break

    if verdict_idx is None:
        print(f'  WARNING Q{q_num}: no Correct/Incorrect found')
        return None

    # Lines before verdict: question text + options
    pre_verdict = lines[:verdict_idx]
    # Lines after verdict: explanation
    post_verdict = lines[verdict_idx + 1:]

    # Find question text: everything up to the last "?" line
    # Then options are the lines between "?" and verdict
    q_text_parts = []
    opts_start = None

    # Find where question ends (last "?")
    last_q_mark = -1
    for i, line in enumerate(pre_verdict):
        if '?' in line:
            last_q_mark = i

    if last_q_mark == -1:
        # No "?" found - try ":" as question ender or just use first N-4 lines
        # Fallback: assume last 4 lines are options
        if len(pre_verdict) >= 4:
            q_text_parts = pre_verdict[:-4]
            opts_lines = pre_verdict[-4:]
        else:
            print(f'  WARNING Q{q_num}: cannot find question text boundary')
            return None
    else:
        q_text_parts = pre_verdict[:last_q_mark + 1]
        opts_lines = pre_verdict[last_q_mark + 1:]

    # Clean question text
    q_text = ' '.join(q_text_parts)
    # Remove noise words that may have leaked through
    for noise in ['Randomized Test – AWS Certified Cloud Practitioner', 'AWS Certified Cloud']:
        q_text = q_text.replace(noise, '').strip()

    # Clean options (should be 4)
    opts = [l for l in opts_lines if l and l not in ('Correct', 'Incorrect')]
    # Filter out lines that are clearly navigation noise
    opts = [o for o in opts if len(o) > 3 and not o.startswith('AWS Certified')]
    # Remove timestamp/date patterns still present
    opts = [o for o in opts if not re.match(r'^\d{2}/\d{2}/\d{4}', o)]
    opts = [o for o in opts if not re.match(r'^(Exam|Exama)\s*\(', o)]
    opts = [o for o in opts if 'Randomized T' not in o]

    # Merge continuation lines (lines starting with lowercase = continuation of previous)
    merged = []
    for line in opts:
        if merged and line and line[0].islower():
            merged[-1] = merged[-1] + ' ' + line
        else:
            merged.append(line)
    opts = merged

    if len(opts) != 4:
        print(f'  WARNING Q{q_num}: expected 4 options, got {len(opts)}: {opts}')
        if len(opts) > 4:
            # Try to remove any remaining noise by picking 4 longest/most meaningful
            opts_clean = [o for o in opts if len(o) > 10]
            if len(opts_clean) == 4:
                opts = opts_clean
            elif len(opts_clean) > 4:
                opts = opts_clean[:4]
            else:
                opts = opts[:4]
        elif len(opts) < 4:
            return None

    # Find correct answer from "Hence, the correct answer is: X"
    explanation_text = '\n'.join(post_verdict)
    hence_match = re.search(
        r'Hence,\s+the\s+correct\s+answer(?:s)?\s+(?:is|are):\s+(.+?)(?:\.|$)',
        explanation_text, re.IGNORECASE | re.MULTILINE
    )

    correct_answer_text = None
    if hence_match:
        correct_answer_text = hence_match.group(1).strip()
    else:
        print(f'  WARNING Q{q_num}: no "Hence, the correct answer is:" found')
        # Try alternative patterns
        alt = re.search(r'correct answer(?:s)?\s+(?:is|are):\s+(.+?)(?:\.|$)',
                        explanation_text, re.IGNORECASE | re.MULTILINE)
        if alt:
            correct_answer_text = alt.group(1).strip()

    if correct_answer_text is None:
        print(f'  WARNING Q{q_num}: cannot determine correct answer')
        return None

    # Find which option index matches the correct answer
    correct_idx = None
    for i, opt in enumerate(opts):
        if correct_answer_text.lower() in opt.lower() or opt.lower() in correct_answer_text.lower():
            correct_idx = i
            break

    # Fuzzy match if exact not found
    if correct_idx is None:
        for i, opt in enumerate(opts):
            # Check significant word overlap
            ca_words = set(correct_answer_text.lower().split())
            opt_words = set(opt.lower().split())
            overlap = len(ca_words & opt_words)
            if overlap >= min(2, len(ca_words)):
                correct_idx = i
                break

    if correct_idx is None:
        print(f'  WARNING Q{q_num}: could not match "{correct_answer_text}" to opts: {opts}')
        return None

    # Build explanation (clean it)
    exp_lines = []
    for line in post_verdict:
        if line.startswith('References:') or line.startswith('Check out') or line.startswith('https://'):
            break
        if line.startswith('http'):
            continue
        # Skip noise in explanation
        if re.match(r'^\d{2}/\d{2}/\d{4}', line):
            continue
        if re.match(r'^(Exam|Exama)\s*\(', line) or 'Randomized T' in line:
            continue
        exp_lines.append(line)

    exp_text = ' '.join(exp_lines).strip()
    # Truncate at References
    for marker in ['References:', 'Check out this', 'Check out these']:
        if marker in exp_text:
            exp_text = exp_text[:exp_text.index(marker)].strip()
    # Clean lingering noise
    exp_text = re.sub(r'\d{2}/\d{2}/\d{4},?\s*\d+:\d+\s*[ap]\.\s*m\.', '', exp_text)
    exp_text = re.sub(r'Exam\s*\(Rand\w*', '', exp_text)

    # Clean up extra spaces
    exp_text = re.sub(r'\s+', ' ', exp_text).strip()
    q_text = re.sub(r'\s+', ' ', q_text).strip()
    # Clean question text from noise
    q_text = re.sub(r'Exam\s*\(Rand\w*', '', q_text).strip()

    # Assign domain
    domain = assign_domain(q_text + ' ' + exp_text + ' ' + ' '.join(opts))

    print(f'  Q{q_num}: OK | domain={domain} | correct="{opts[correct_idx]}"')

    return {
        'q': q_text,
        'opts': opts,
        'c': correct_idx,
        'exp': exp_text[:600],  # keep reasonable length
        'd': domain,
        '_source': 'TD_test11',
        '_q_num': q_num,
    }


def deduplicate(new_qs, existing_qs):
    """Remove questions already in existing list (fuzzy match on first 60 chars of question)."""
    existing_snippets = set()
    for q in existing_qs:
        snippet = q['q'][:60].lower().strip()
        existing_snippets.add(snippet)

    unique = []
    dupes = 0
    for q in new_qs:
        snippet = q['q'][:60].lower().strip()
        if snippet in existing_snippets:
            dupes += 1
        else:
            unique.append(q)
            existing_snippets.add(snippet)

    return unique, dupes


def main():
    print('Extracting main content lines...')
    lines = extract_main_lines(PDF)
    print(f'Total lines extracted: {len(lines)}')

    print('\nParsing questions...')
    questions = parse_questions(lines)
    print(f'\nExtracted {len(questions)} questions')

    # Load existing questions
    with open(PREGUNTAS_JSON, encoding='utf-8') as f:
        existing = json.load(f)
    print(f'Existing questions: {len(existing)}')

    # Deduplicate
    unique, dupes = deduplicate(questions, existing)
    print(f'New unique questions: {len(unique)} (duplicates skipped: {dupes})')

    if not unique:
        print('No new questions to add.')
        return

    # Assign IDs starting from max existing
    max_id = max(q['id'] for q in existing) if existing else 0
    for i, q in enumerate(unique):
        q['id'] = max_id + i + 1
        # Remove internal fields
        del q['_source']
        del q['_q_num']

    # Preview first 3
    print('\n--- Preview of first 3 new questions ---')
    for q in unique[:3]:
        print(f'\nQ{q["id"]}: {q["q"][:80]}...')
        for j, opt in enumerate(q['opts']):
            marker = '✓' if j == q['c'] else ' '
            print(f'  [{marker}] {opt}')
        print(f'  Domain: {q["d"]}')

    # Save
    output_path = PREGUNTAS_JSON.replace('preguntas.json', 'test11_extracted.json')
    all_questions = existing + unique
    print(f'\nTotal questions after merge: {len(all_questions)}')
    print(f'Saving new questions to: {output_path}')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(unique, f, ensure_ascii=False, indent=2)
    print('Done! Review test11_extracted.json before merging into preguntas.json')


if __name__ == '__main__':
    main()
