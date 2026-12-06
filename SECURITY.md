# Security policy

## Reporting a vulnerability

Report vulnerabilities privately through GitHub: open the repository's **Security** tab and choose **Report a vulnerability**. Do not open a public issue for a security problem.

Include what you found, how to reproduce it, and the impact you expect. You should get an acknowledgement within seven days.

## Scope

In scope: the token verifier and resource server in `src/agentid`, the scripts under `samples/`, the Terraform for GitHub Actions federation to Microsoft Entra ID and Google Cloud, and the workflow template. Examples include a token that passes verification when it should not, a scope check that can be bypassed, and a trust condition in the Terraform that is broader than documented.

Out of scope: vulnerabilities in GitHub, Microsoft Entra ID, Google Cloud, or their SDKs and providers. Report those to the vendor.

## Supported versions

Only the latest release on the default branch receives fixes.
