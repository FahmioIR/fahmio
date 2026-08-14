# Security Policy

## Baseline

AI Learning Twin is intended for educational use and may eventually process data about minors. Security and privacy are product requirements.

### Never commit
- API keys
- `.env` values
- credentials
- real student personally identifiable information
- production datasets
- copyrighted textbook binaries

### Development data
Use synthetic learner IDs and synthetic assessment records until a formal data-governance policy and consent model are approved.

### AI
Model outputs are untrusted input. Validate structured outputs before applying them to mastery state or learning recommendations.
