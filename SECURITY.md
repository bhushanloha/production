# Security Best Practices - E-Commerce API

## Overview

This document outlines security best practices for the E-commerce API in development, testing, and production environments.

## Table of Contents

1. [Authentication & Authorization](#authentication--authorization)
2. [API Security](#api-security)
3. [Data Protection](#data-protection)
4. [Deployment Security](#deployment-security)
5. [Incident Response](#incident-response)
6. [Compliance](#compliance)

## Authentication & Authorization

### JWT Best Practices

```python
# settings.py
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
}
```

**Security Measures:**
- ✅ Short-lived access tokens (5 minutes)
- ✅ Refresh token rotation enabled
- ✅ Token blacklisting on logout
- ✅ Secure signing algorithm (HS256)

### Password Security

```python
# settings.py
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 12},
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]
```

**Password Requirements:**
- ✅ Minimum 12 characters
- ✅ Cannot be similar to username/email
- ✅ Not a common password
- ✅ Not entirely numeric

### Role-Based Access Control (RBAC)

```python
# permissions.py
from rest_framework import permissions

class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Allow admin to create/update/delete.
    Allow others to read.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Object-level permission - owner or admin only.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and (request.user.is_staff or obj.user == request.user)
```

**Implementation:**
```python
# views.py
class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    # Only owners can view/edit their orders
```

### Multi-Factor Authentication (Optional)

```python
# For enhanced security, implement MFA
# Libraries: django-otp, qrcode

# Installation
pip install django-otp qrcode

# Usage
from django_otp.decorators import otp_required

@otp_required
def sensitive_endpoint(request):
    pass
```

## API Security

### CORS Configuration

```python
# settings.py - Restrict to specific domains
CORS_ALLOWED_ORIGINS = [
    "https://yourdomain.com",
    "https://www.yourdomain.com",
    "https://app.yourdomain.com",
]

# Never use:
CORS_ALLOW_ALL_ORIGINS = True  # DANGEROUS!
```

### Rate Limiting

```python
# throttling.py
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class BurstRateThrottle(AnonRateThrottle):
    scope = 'burst'
    rate = '60/hour'

class SustainedRateThrottle(UserRateThrottle):
    scope = 'sustained'
    rate = '1000/day'

# settings.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'core.throttling.BurstRateThrottle',
        'core.throttling.SustainedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'burst': '100/hour',
        'sustained': '10000/day',
    }
}
```

### SQL Injection Prevention

```python
# ✅ SAFE - Using ORM
from apps.catalog.models import Product

products = Product.objects.filter(name=user_input)  # Safe!

# ❌ UNSAFE - Raw SQL
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute(f"SELECT * FROM catalog_product WHERE name = '{user_input}'")  # SQL Injection!

# ✅ SAFE - Parameterized queries if raw SQL needed
with connection.cursor() as cursor:
    cursor.execute("SELECT * FROM catalog_product WHERE name = %s", [user_input])  # Safe!
```

### CSRF Protection

```python
# settings.py - Already enabled by default
MIDDLEWARE = [
    'django.middleware.csrf.CsrfViewMiddleware',
]

# For API, use JWT which is CSRF-proof
# Ensure CSRF_TRUSTED_ORIGINS for cross-domain requests
CSRF_TRUSTED_ORIGINS = [
    "https://yourdomain.com",
]
```

### Serializer Input Validation

```python
# serializers.py
from rest_framework import serializers

class ProductSerializer(serializers.ModelSerializer):
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be positive")
        if value > 999999.99:
            raise serializers.ValidationError("Price too high")
        return value

    def validate_name(self, value):
        if len(value) > 255:
            raise serializers.ValidationError("Name too long")
        return value

    class Meta:
        model = Product
        fields = ['id', 'name', 'price']
```

### Content Security Policy

```python
# nginx.conf
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;
```

## Data Protection

### Encryption at Rest

```python
# For sensitive data, encrypt before storing
from django_encrypted_model_fields.fields import EncryptedTextField

class User(models.Model):
    social_security_number = EncryptedTextField()  # Encrypted in database
```

### Encryption in Transit

```nginx
# nginx.conf - Force HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;  # Redirect HTTP to HTTPS
}

# Enable HTTP/2 and modern TLS
listen 443 ssl http2;
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers HIGH:!aNULL:!MD5;
```

### Sensitive Data Logging

```python
# logging.py - Don't log sensitive data
import logging

# Remove sensitive fields
SENSITIVE_FIELDS = ['password', 'token', 'secret', 'card_number', 'ssn']

class SensitiveDataFilter(logging.Filter):
    def filter(self, record):
        for field in SENSITIVE_FIELDS:
            if field in record.msg:
                record.msg = record.msg.replace(field, '***')
        return True

# Apply filter
logger = logging.getLogger('django')
logger.addFilter(SensitiveDataFilter())
```

### GDPR Compliance

```python
# models.py - Add GDPR fields
class User(models.Model):
    gdpr_consent = models.BooleanField(default=False)
    data_collected_at = models.DateTimeField(auto_now_add=True)

# Deletion endpoint
class UserDeletionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Permanently delete user data (GDPR right to be forgotten)"""
        user = request.user
        # Delete user data
        user.delete()
        return Response(status=204)
```

## Deployment Security

### Environment Variables

```bash
# ✅ SAFE - Use .env file (never committed)
SECRET_KEY=<long-random-string>
DEBUG=False
DATABASE_PASSWORD=<strong-password>

# ❌ UNSAFE - Hardcoding secrets
SECRET_KEY = "secret123"  # In version control!
```

### Database Security

```bash
# PostgreSQL - Create user with limited privileges
CREATE USER ecommerce_app WITH PASSWORD 'strong_password';
GRANT CONNECT ON DATABASE ecommerce TO ecommerce_app;
GRANT USAGE ON SCHEMA public TO ecommerce_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ecommerce_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO ecommerce_app;

# Enable SSL for database connections
sslmode=require in DATABASE_URL
```

### Firewall Configuration

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp      # SSH (restrict to office IP)
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw deny from any to any port 3306  # Block MySQL
sudo ufw deny from any to any port 6379  # Block Redis
sudo ufw enable
```

### SSH Security

```bash
# Disable root login
PermitRootLogin no

# Disable password auth (use key-based only)
PasswordAuthentication no

# Change default SSH port (obscurity, not real security)
Port 2222

# Limit auth attempts
MaxAuthTries 3
MaxSessions 5
```

### Docker Security

```dockerfile
# Dockerfile - Run as non-root user
RUN useradd -m -u 1000 appuser
USER appuser

# Don't run secrets in ENV (use Docker Secrets)
# Use read-only filesystem
# Scan images: docker scan <image>
```

### Secrets Management

```python
# AWS Secrets Manager (production)
import boto3
import json

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

# Usage
db_password = get_secret('ecommerce/db-password')
```

## Incident Response

### Security Monitoring

```bash
# Monitor application logs for suspicious activity
docker-compose logs --follow web | grep -i "error\|warning\|exception"

# Check system logs
sudo tail -f /var/log/syslog | grep -i "fail\|error"

# Monitor database connections
psql -U postgres -d ecommerce -c "SELECT * FROM pg_stat_activity;"
```

### Incident Checklist

When security breach is suspected:

1. **Isolate**: Take affected servers offline if necessary
2. **Preserve**: Collect logs and forensic data
3. **Assess**: Determine scope and impact
4. **Notify**: Alert affected users if data exposure confirmed
5. **Remediate**: Apply patches and security fixes
6. **Review**: Post-incident analysis and improvements

### Password Reset After Breach

```python
# Force all users to reset passwords
from django.contrib.auth.models import User

users = User.objects.all()
for user in users:
    user.set_password('!temporary!')  # Generate random temporary password
    user.save()

# Send password reset emails
from django.contrib.auth.forms import PasswordResetForm
form = PasswordResetForm({'email': user.email})
form.save()
```

## Compliance

### Regular Security Audits

```bash
# Dependency scanning for vulnerabilities
pip install safety
safety check

# Code security scanning
pip install bandit
bandit -r src/

# OWASP Top 10 check
# Regularly review: https://owasp.org/Top10/
```

### Security Headers

```nginx
# nginx.conf - Add security headers
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header X-Frame-Options DENY always;
add_header X-Content-Type-Options nosniff always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
```

### API Rate Limiting Headers

```python
# Response headers show rate limit info
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 75
X-RateLimit-Reset: 1609459200
```

### Penetration Testing

Conduct annual penetration tests:
- SQL injection attempts
- Authentication bypass
- Authorization bypass
- Data exposure
- API abuse

### Security Checklist

- [ ] All dependencies up-to-date
- [ ] No hardcoded secrets
- [ ] HTTPS enforced
- [ ] CORS configured
- [ ] Rate limiting enabled
- [ ] Input validation on all endpoints
- [ ] Logging configured
- [ ] Database backups tested
- [ ] SSL certificate valid
- [ ] Firewall rules restrictive
- [ ] SSH key-based only
- [ ] Regular security audits scheduled
- [ ] Incident response plan documented
- [ ] Staff security training current

---

**Last Updated**: May 2026
**Review Schedule**: Quarterly
