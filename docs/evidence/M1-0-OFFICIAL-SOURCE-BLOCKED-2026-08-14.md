# M1.0 Official Source Access Incident — 2026-08-14

Observed at: 2026-08-14T12:13:40.0001844+03:30
Candidate page: https://www.chap.sch.ir/books/13171
Effective URL observed: https://www.chap.sch.ir/books/13171
Secure curl exit code: 35
Classification: tls_certificate_expired

Secure fetch error:
----- BEGIN ERROR -----
curl: (35) schannel: next InitializeSecurityContext failed: SEC_E_CERT_EXPIRED (0x80090328) - The received certificate has expired.
----- END ERROR -----

Security decision:
- certificate validation was not bypassed
- insecure curl flags were not used
- no source page was marked live-verified
- no textbook PDF/full text was persisted
- no book code, school year or chapter title was asserted

Lifecycle decision:
- Issue remains OPEN
- Pull Request remains DRAFT
- CI may validate the blocked-state contract
- merge/tag/release are forbidden until official source recovery
