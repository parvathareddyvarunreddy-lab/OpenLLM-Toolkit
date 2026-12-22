# Security policy

Security fixes target the latest main branch. Use **Security → Report a vulnerability** on GitHub. If private reporting is unavailable, open an issue asking for a private contact without disclosing details. Include affected version, operating system, impact and minimal sanitized reproduction privately. Revoke exposed keys immediately and check provider usage.

## Trust boundary

Use a trusted single-user machine. Local processes can call the server directly and use enabled credentials. Host and Origin checks protect the browser boundary and do not authenticate local clients. Do not forward the port, put it on a shared network or expose the container to untrusted peers. Anyone with browser profile access can see usage metadata. Browser extensions, history restoration, crash dumps and provider logs are outside the app's control.

Cloud destinations are fixed HTTPS hosts. Local Ollama uses plain HTTP on loopback. Two simultaneous generations are allowed per process. This limits concurrency and does not limit spending. Stop the server when done. Only use scoped keys, configure provider-side spending controls and never paste a key into a prompt, repository or issue. Keep Python, Docker and dependencies patched.

Public hosting would require authentication, per-user isolation, TLS, quotas, request limits and a separate deployment security review.
