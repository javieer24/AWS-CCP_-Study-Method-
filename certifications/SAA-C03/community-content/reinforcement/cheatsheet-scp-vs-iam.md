# Quick Guide

## Decision Table

| Requirement or distinction | Appropriate choice | Limitation to remember |
|---|---|---|
| Restrict what the root user can do in a member account | Attach a Service Control Policy (SCP) at the account or OU level with an explicit `Deny` that applies to all principals (no `Principal` exclusion). | IAM policies cannot restrict the root user at all; only an SCP (or an RCP for resource-based access) applies to root in a member account. An SCP's `Deny` applies regardless of which principal, including root, made the request. |
| SCP scope boundaries | SCPs apply to all accounts under the OU/account they are attached to, except the organization's management account. | SCPs never restrict the management (root) account of the Organization itself, specifically to avoid accidentally locking out organization administration. |
| Prevent a member account from leaving the organization | SCP with `Deny` on `organizations:LeaveOrganization`, attached at the OU level covering that account. | This must be an SCP, not an IAM policy; a member account's root or IAM principals cannot be blocked from this action via IAM policy alone. |
| Prevent disabling security services (CloudTrail, GuardDuty, Config) | SCP with `Deny` on actions like `cloudtrail:StopLogging`, `cloudtrail:DeleteTrail`, `guardduty:DeleteDetector`, `guardduty:DisassociateFromMasterAccount`, applied at the OU level. | SCPs set a permissions ceiling; they do not themselves generate alerts or remediate. Pair with CloudTrail log integrity and Config/GuardDuty monitoring for detection, since an SCP only blocks the API call. |
| Ceiling vs. grant | An SCP (or default FullAWSAccess SCP) restricts the maximum available permissions; it never grants any permission by itself. | Even with a permissive SCP, an IAM identity or resource policy must still explicitly allow an action for it to succeed. Removing the default FullAWSAccess SCP without adding an equivalent allow will block everything in that OU. |

## Recurring Pitfalls

- **Assuming an IAM policy can restrict root:** Root user actions in any account are not subject to IAM identity-based or resource-based policies; only SCPs (Organizations) can constrain root in a member account.
- **Attaching the restrictive SCP to the organization's management account expecting it to limit its root user:** SCPs do not apply to the management account; this is a deliberate safeguard against Organization-wide lockout, not an oversight to work around.
- **Forgetting to target "all principals" in the Deny statement:** An SCP Deny without excluding any principal (i.e., no `Condition` that excludes root) is what makes it bind root; a Deny that is accidentally scoped only to IAM roles will not stop root-level API calls.
- **Treating SCPs as a detection/monitoring control:** An SCP blocks the API call outright (often surfacing as an AccessDenied); it does not itself alert, log the attempt distinctly, or remediate—pair it with CloudTrail/GuardDuty for visibility into denied attempts.

## AWS References

[Service control policies (SCPs)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html), [SCP effects on permissions](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_effects.html), [Strategies for using SCPs](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_strategies.html), [Root user credentials and permissions](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-tasks.html).
