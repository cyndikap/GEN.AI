# IT Support Knowledge Base – L0 Agent

---

## KB-001 — Online Banking Login Failure

### Problem
Customer cannot log into online banking.

### Symptoms
- Error message: "Invalid credentials"
- Multiple failed login attempts
- Account may be temporarily locked

### Root Cause
- Incorrect password entered repeatedly
- Keyboard layout issues (Caps Lock)
- Password expired

### Resolution
- Ask the customer to reset their password
- Verify keyboard language and Caps Lock
- Advise to wait 15 minutes if account is locked

### Escalation to L1
- If login still fails after password reset
- If customer reports error despite correct credentials

---

## KB-002 — Session Expires Immediately After Login

### Problem
Customer logs in successfully but is logged out immediately.

### Symptoms
- Session timeout occurs within seconds
- Happens on browser or mobile app

### Root Cause
- Browser cookies disabled
- App version outdated
- Network instability

### Resolution
- Ask customer to enable cookies
- Clear browser cache
- Update mobile application

### Escalation to L1
- If issue persists after environment checks
- If reproduced across multiple devices

---

## KB-003 — Account Locked After Multiple Attempts

### Problem
Customer account is locked due to repeated failed login attempts.

### Symptoms
- Error: "Account locked"
- Login attempt rejected

### Root Cause
- Brute-force protection triggered
- Forgotten credentials

### Resolution
- Inform customer of temporary lock
- Ask them to wait lock duration
- Guide through account unlock or reset

### Escalation to L1
- If lock persists beyond expected duration
- If suspicious activity is suspected

---

## KB-004 — Suspicious Authentication Activity

### Problem
Customer reports suspicious login activity.

### Symptoms
- Login notifications from unknown devices
- Unrecognized IP addresses
- Security alerts

### Root Cause
- Compromised credentials
- Phishing attack
- Use of public/shared devices

### Resolution
- Immediately reset password
- Revoke active sessions
- Enable or enforce MFA

### Escalation to L1
- If fraud is suspected
- If unauthorized transactions are reported

---

## KB-005 — Mobile App Authentication Error

### Problem
Customer cannot authenticate via mobile app.

### Symptoms
- "Authentication failed" message
- App crashes on login

### Root Cause
- App version incompatible
- OS version unsupported
- Cached credentials corrupted

### Resolution
- Update mobile app
- Restart device
- Reinstall application

### Escalation to L1
- If issue persists after reinstall
- If backend error is suspected
``