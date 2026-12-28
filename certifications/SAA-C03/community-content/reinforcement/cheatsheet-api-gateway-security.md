# Quick Guide

## Decision Table

| Requirement or distinction | Appropriate choice | Limitation to remember |
|---|---|---|
| Restrict a public (edge-optimized or regional) API by source IP | Attach a resource policy to the API with an `IpAddress`/`NotIpAddress` condition on `aws:SourceIp`. | Security Groups do not apply to API Gateway for edge-optimized or regional endpoints; there is no ENI in a customer VPC to attach one to for this traffic path. |
| Restrict a private API to specific VPCs/VPC endpoints | Use a resource policy with a `StringEquals` condition on `aws:SourceVpc` or `aws:SourceVpce`, combined with a VPC endpoint policy on the interface endpoint. | A private API is only reachable through an interface VPC endpoint; both the API resource policy and the VPC endpoint policy can constrain access, and both should be checked when access is unexpectedly denied or allowed. |
| Restrict which AWS principals can invoke the API | Resource policy with `Principal` and `Condition` (e.g., `aws:PrincipalOrgID`). | A resource policy is evaluated in addition to any IAM authorization already configured on the method; it does not replace method-level authorizers (IAM, Lambda, Cognito). |
| "Attach a security group to the API" style answer | This is not a valid control for API Gateway edge/regional endpoints. | Security groups govern ENI-level network traffic inside a VPC; API Gateway's edge and regional endpoint types are not deployed as ENIs you control, so SGs have no effect there. |
| Private API inside a VPC, traffic originates from within the VPC | Combine a VPC endpoint (interface, `execute-api`) with an endpoint policy and, separately, security groups on the interface endpoint's ENIs to control network reachability to the endpoint itself. | Security groups here control access to the VPC endpoint's network interface, not to the API's authorization logic; the resource policy and endpoint policy still govern who/what can invoke the API. |

## Recurring Pitfalls

- **Choosing a "security group" answer to restrict API Gateway callers by IP:** This is a common distractor. For edge-optimized and regional APIs, IP restriction is done exclusively through a resource policy `Condition` on `aws:SourceIp`, not through Security Groups.
- **Forgetting the VPC endpoint policy when using a private API:** Both the API Gateway resource policy and the interface VPC endpoint's own policy can block or allow traffic; a private API that denies access unexpectedly often has a restrictive VPC endpoint policy, not just a resource policy issue.
- **Assuming a resource policy alone handles authentication:** A resource policy is a coarse network/principal-level gate; fine-grained caller identity and authorization still require IAM, a Lambda authorizer, or a Cognito authorizer on the method.
- **Confusing WAF with resource policies:** AWS WAF (via a web ACL associated with the API stage) is the correct tool for rate-based rules, IP reputation lists, and geo-blocking at scale; resource policy IP conditions are simpler allow/deny lists and do not replace WAF for broader threat mitigation.

## AWS References

[Control access to an API with API Gateway resource policies](https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-resource-policies.html), [IAM condition keys for API Gateway resource policies (aws:SourceIp, aws:SourceVpc, aws:SourceVpce)](https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-resource-policies-examples.html), [Private APIs in Amazon API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-private-apis.html).
