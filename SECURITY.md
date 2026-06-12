# Security

Clean Slate Letters is designed to run locally. It does not need cloud API keys
or third-party Python packages.

## Reporting A Vulnerability

If you find a security issue, please open a GitHub issue with a minimal,
responsible description. If the repository has private vulnerability reporting
enabled, use that instead.

Avoid posting working exploit details publicly until a maintainer has had time
to respond.

## Local Safety Notes

- The web server binds to `127.0.0.1` by default.
- Generated letters are saved to `output/`, which is ignored by git.
- Do not commit private stories, contact lists, records, tokens, or secrets.
- Review `profile.json` before publishing a fork, because it may contain a real
  person's story.
