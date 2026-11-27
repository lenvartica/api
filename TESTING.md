# Testing

The project is structured for unit, integration, security and browser tests.

The first critical security test suite should cover:
- localhost rejection
- RFC1918 rejection
- loopback rejection
- link-local rejection
- embedded credential rejection
- non-HTTP protocol rejection
- redirect validation
- response size limits
- timeout behavior
- sensitive response header redaction
