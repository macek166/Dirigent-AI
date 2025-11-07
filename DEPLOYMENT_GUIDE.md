# Dirigent AI - Deployment Guide

## 🚀 Deployment Preparation

This guide covers deployment preparation, system requirements, and production considerations for the Dirigent AI system.

## System Requirements

### Minimum Requirements

**Hardware:**
- CPU: 2+ cores, 2.0 GHz
- RAM: 4 GB minimum, 8 GB recommended
- Storage: 2 GB free space
- Network: Stable internet connection for API calls

**Software:**
- Python 3.11 or higher
- pip package manager
- Git (for version control)
- Text editor or IDE

**API Access:**
- OpenAI API key with GPT-4 access (required)
- Serper API key for web search (optional but recommended)

### Recommended Production Requirements

**Hardware:**
- CPU: 4+ cores, 3.0 GHz
- RAM: 16 GB or higher
- Storage: 10 GB free space (for logs and outputs)
- Network: High-speed internet with low latency

**Software:**
- Python 3.11+ with virtual environment
- Process manager (systemd, supervisor, or PM2)
- Log rotation system
- Monitoring tools (optional)

## Installation Methods

### Method 1: Standard Installation

```bash
# Clone repository
git clone <repository-url>
cd dirigent-ai

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.template .env
# Edit .env with your API keys

# Verify installation
python -m dirigent_ai.main --diagnostics
```

### Method 2: Docker Deployment (Future)

```dockerfile
# Dockerfile (example for future implementation)
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "-m", "dirigent_ai.main"]
```

### Method 3: Production Setup with Process Manager

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv git

# Create application user
sudo useradd -m -s /bin/bash dirigent
sudo su - dirigent

# Install application
git clone <repository-url> /home/dirigent/dirigent-ai
cd /home/dirigent/dirigent-ai
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp .env.template .env
# Edit .env with production API keys
```

## Environment Configuration

### Production Environment Variables

```bash
# Required API Keys
OPENAI_API_KEY=sk-your-production-openai-key
SERPER_API_KEY=your-production-serper-key

# Production Configuration
DIRIGENT_LOG_LEVEL=INFO
DIRIGENT_TIMEOUT=600
DIRIGENT_MAX_RETRIES=5
DIRIGENT_YAML_MAX_SIZE=204800
DIRIGENT_CREW_MAX_EXECUTION_TIME=3600

# Production Paths
DIRIGENT_VIBES_DIR=/var/lib/dirigent/vibes
DIRIGENT_OUTPUT_DIR=/var/lib/dirigent/output
DIRIGENT_LOGS_DIR=/var/log/dirigent
```

### Security Configuration

```bash
# Secure file permissions
chmod 600 .env
chmod 755 dirigent_ai/
chmod -R 644 dirigent_ai/*.py

# Create secure directories
sudo mkdir -p /var/lib/dirigent/{vibes,output}
sudo mkdir -p /var/log/dirigent
sudo chown -R dirigent:dirigent /var/lib/dirigent
sudo chown -R dirigent:dirigent /var/log/dirigent
```

## Process Management

### Systemd Service (Linux)

Create `/etc/systemd/system/dirigent-ai.service`:

```ini
[Unit]
Description=Dirigent AI Meta-Orchestration System
After=network.target

[Service]
Type=simple
User=dirigent
Group=dirigent
WorkingDirectory=/home/dirigent/dirigent-ai
Environment=PATH=/home/dirigent/dirigent-ai/.venv/bin
ExecStart=/home/dirigent/dirigent-ai/.venv/bin/python -m dirigent_ai.main --daemon
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

**Service Management:**
```bash
# Enable and start service
sudo systemctl enable dirigent-ai
sudo systemctl start dirigent-ai

# Check status
sudo systemctl status dirigent-ai

# View logs
sudo journalctl -u dirigent-ai -f
```

### Supervisor Configuration

Create `/etc/supervisor/conf.d/dirigent-ai.conf`:

```ini
[program:dirigent-ai]
command=/home/dirigent/dirigent-ai/.venv/bin/python -m dirigent_ai.main --daemon
directory=/home/dirigent/dirigent-ai
user=dirigent
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/dirigent/supervisor.log
stdout_logfile_maxbytes=10MB
stdout_logfile_backups=5
```

**Supervisor Management:**
```bash
# Update configuration
sudo supervisorctl reread
sudo supervisorctl update

# Control service
sudo supervisorctl start dirigent-ai
sudo supervisorctl stop dirigent-ai
sudo supervisorctl restart dirigent-ai
sudo supervisorctl status dirigent-ai
```

## Monitoring and Logging

### Log Configuration

**Production Logging Setup:**
```python
# In dirigent_ai/config.py
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'simple': {
            'format': '%(levelname)s - %(message)s'
        }
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/dirigent/application.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5,
            'formatter': 'detailed'
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple'
        }
    },
    'loggers': {
        'dirigent_ai': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': False
        }
    }
}
```

### Log Rotation

**Logrotate Configuration** (`/etc/logrotate.d/dirigent-ai`):
```
/var/log/dirigent/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 dirigent dirigent
    postrotate
        systemctl reload dirigent-ai
    endscript
}
```

### Health Monitoring

**Health Check Script** (`scripts/health_check.py`):
```python
#!/usr/bin/env python3
"""Health check script for Dirigent AI system."""

import sys
import subprocess
import json
from pathlib import Path

def check_system_health():
    """Run comprehensive system health check."""
    try:
        # Run diagnostics
        result = subprocess.run([
            sys.executable, '-m', 'dirigent_ai.main', '--diagnostics'
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ System health check passed")
            return True
        else:
            print(f"❌ System health check failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Health check timed out")
        return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

if __name__ == "__main__":
    healthy = check_system_health()
    sys.exit(0 if healthy else 1)
```

**Cron Job for Health Monitoring:**
```bash
# Add to crontab (crontab -e)
*/5 * * * * /home/dirigent/dirigent-ai/scripts/health_check.py >> /var/log/dirigent/health.log 2>&1
```

## Performance Optimization

### Production Optimizations

**1. API Rate Limiting:**
```python
# In dirigent_ai/config.py
API_RATE_LIMITS = {
    'openai_requests_per_minute': 60,
    'serper_requests_per_minute': 100,
    'max_concurrent_crews': 3
}
```

**2. Caching Configuration:**
```python
# Enable result caching for repeated vibes
CACHE_CONFIG = {
    'enabled': True,
    'cache_dir': '/var/cache/dirigent',
    'max_cache_size_mb': 1000,
    'cache_ttl_hours': 24
}
```

**3. Resource Limits:**
```python
# Production resource limits
RESOURCE_LIMITS = {
    'max_vibe_length': 10000,
    'max_yaml_size': 204800,
    'max_execution_time': 3600,
    'max_memory_mb': 2048
}
```

### Performance Monitoring

**System Metrics Collection:**
```bash
# Install monitoring tools
pip install psutil prometheus-client

# Create metrics endpoint
python scripts/metrics_server.py &
```

**Key Metrics to Monitor:**
- Request processing time
- API call success rates
- Memory usage
- Disk space utilization
- Error rates by category
- Queue lengths (if applicable)

## Security Considerations

### API Key Security

**1. Environment Variable Security:**
```bash
# Secure environment file
sudo chown root:dirigent .env
sudo chmod 640 .env

# Use systemd environment files
sudo mkdir -p /etc/dirigent
sudo cp .env /etc/dirigent/environment
sudo chown root:dirigent /etc/dirigent/environment
sudo chmod 640 /etc/dirigent/environment
```

**2. API Key Rotation:**
```bash
# Create key rotation script
#!/bin/bash
# scripts/rotate_keys.sh

# Backup current keys
cp .env .env.backup.$(date +%Y%m%d)

# Update with new keys (implement your key management logic)
# Restart service
sudo systemctl restart dirigent-ai
```

### Network Security

**1. Firewall Configuration:**
```bash
# Allow only necessary outbound connections
sudo ufw allow out 443/tcp  # HTTPS for API calls
sudo ufw allow out 53/tcp   # DNS
sudo ufw allow out 53/udp   # DNS
```

**2. API Endpoint Security:**
```python
# Implement request validation
def validate_api_request(request):
    # Validate request size
    if len(request) > MAX_REQUEST_SIZE:
        raise ValueError("Request too large")
    
    # Validate content
    if not is_safe_content(request):
        raise ValueError("Unsafe content detected")
    
    return True
```

## Backup and Recovery

### Backup Strategy

**1. Configuration Backup:**
```bash
#!/bin/bash
# scripts/backup_config.sh

BACKUP_DIR="/var/backups/dirigent/$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"

# Backup configuration
cp .env "$BACKUP_DIR/"
cp -r .kiro/ "$BACKUP_DIR/"
cp -r vibes/ "$BACKUP_DIR/"

# Backup logs (last 7 days)
find /var/log/dirigent -name "*.log" -mtime -7 -exec cp {} "$BACKUP_DIR/" \;

# Create archive
tar -czf "/var/backups/dirigent-$(date +%Y%m%d).tar.gz" -C /var/backups dirigent/
```

**2. Automated Backup:**
```bash
# Add to crontab
0 2 * * * /home/dirigent/dirigent-ai/scripts/backup_config.sh
```

### Recovery Procedures

**1. Configuration Recovery:**
```bash
# Restore from backup
tar -xzf /var/backups/dirigent-YYYYMMDD.tar.gz -C /tmp/
cp /tmp/dirigent/.env /home/dirigent/dirigent-ai/
cp -r /tmp/dirigent/.kiro/ /home/dirigent/dirigent-ai/
sudo systemctl restart dirigent-ai
```

**2. System Recovery:**
```bash
# Complete system recovery
cd /home/dirigent
rm -rf dirigent-ai
git clone <repository-url> dirigent-ai
cd dirigent-ai
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Restore configuration
cp /var/backups/dirigent/latest/.env .
cp -r /var/backups/dirigent/latest/.kiro/ .

# Restart services
sudo systemctl restart dirigent-ai
```

## Scaling Considerations

### Horizontal Scaling

**1. Load Balancer Configuration:**
```nginx
# nginx configuration for multiple instances
upstream dirigent_backend {
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    listen 80;
    server_name dirigent.example.com;
    
    location / {
        proxy_pass http://dirigent_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**2. Multi-Instance Deployment:**
```bash
# Deploy multiple instances
for port in 8001 8002 8003; do
    cp -r dirigent-ai dirigent-ai-$port
    cd dirigent-ai-$port
    
    # Configure unique ports and paths
    sed -i "s/PORT=8000/PORT=$port/" .env
    
    # Start instance
    systemctl start dirigent-ai-$port
done
```

### Vertical Scaling

**Resource Optimization:**
```python
# Optimize for larger workloads
PRODUCTION_CONFIG = {
    'max_concurrent_crews': 10,
    'worker_pool_size': 20,
    'memory_limit_mb': 8192,
    'timeout_seconds': 7200
}
```

## Maintenance Procedures

### Regular Maintenance Tasks

**Daily:**
- Check system health
- Monitor log files for errors
- Verify API key validity
- Check disk space usage

**Weekly:**
- Rotate log files
- Update system dependencies
- Review performance metrics
- Clean temporary files

**Monthly:**
- Update Python packages
- Review and rotate API keys
- Backup configuration
- Performance optimization review

### Maintenance Scripts

**System Cleanup:**
```bash
#!/bin/bash
# scripts/cleanup.sh

# Clean old logs
find /var/log/dirigent -name "*.log.*" -mtime +30 -delete

# Clean old outputs
find /var/lib/dirigent/output -name "*" -mtime +7 -delete

# Clean temporary files
find /tmp -name "dirigent_*" -mtime +1 -delete

# Restart service to free memory
sudo systemctl restart dirigent-ai
```

**Dependency Updates:**
```bash
#!/bin/bash
# scripts/update_dependencies.sh

cd /home/dirigent/dirigent-ai
source .venv/bin/activate

# Backup current requirements
cp requirements.txt requirements.txt.backup

# Update packages
pip list --outdated --format=freeze | grep -v '^\-e' | cut -d = -f 1 | xargs -n1 pip install -U

# Test system after updates
python -m dirigent_ai.main --diagnostics

# If tests pass, save new requirements
pip freeze > requirements.txt
```

This deployment guide provides comprehensive instructions for production deployment, monitoring, security, and maintenance of the Dirigent AI system.