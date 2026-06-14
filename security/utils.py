import requests
from user_agents import parse
from django.core.cache import cache
from .models import SuspiciousActivity, SecurityAlert

def get_client_ip(request):
    """Get client IP address from request"""

    x_forwarded_for =request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')



def get_user_agent(request):
    """Get user agent from request"""
    
    return request.META.get('HTTP_USER_AGENT')


def parse_device_info(request):
     """
    Parse device information from request
    Returns: dict with device, browser, OS info
    """
     
     user_agent_string = get_user_agent(request)
     user_agent = parse(user_agent_string)

    # Determine device type
     if user_agent.is_mobile:
       device_type = 'Mobile'
    
     elif user_agent.is_tablet:
       device_type = 'Tablet'
    
     elif user_agent.is_pc:
       device_type = 'Desktop'

     else:
       device_type = 'Unknown'

    # Get device name]
     device_name = user_agent.device.family or 'Unknown'

     # Browser info
     browser = user_agent.browser.family or 'Unknown'
     browser_version = user_agent.browser.version_string or 'Unknown'
     # OS info
     os = user_agent.os.family or 'Unknown'
     os_version = user_agent.os.version_string or 'Unknown'
    
     return {
        'device_type': device_type,
        'device_name': device_name,
        'browser': browser,
        'browser_version': browser_version,
        'os': os,
        'os_version': os_version,
        'user_agent_string': user_agent_string
    }



def get_location_from_ip(ip_address):
    """
    Get location from IP address using free API
    """
    if not ip_address or ip_address.startswith('127.') or ip_address.startswith('192.168'):
        return 'Local Network'
    
    # Check cache first
    cache_key = f"ip_location_{ip_address}"
    cached_location = cache.get(cache_key)
    if cached_location:
        return cached_location
    
    try:
        # Using free ip-api.com
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=2)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                location = f"{data.get('city', 'Unknown')}, {data.get('country', 'Unknown')}"
                # Cache for 1 hour
                cache.set(cache_key, location, 3600)
                return location
    except Exception:
        pass
    
    return 'Unknown'


def get_isp_from_ip(ip_address):
    """
    Get ISP from IP address
    """
    if not ip_address or ip_address.startswith('127.') or ip_address.startswith('192.168'):
        return 'Local Network'
    
    cache_key = f"ip_isp_{ip_address}"
    cached_isp = cache.get(cache_key)
    if cached_isp:
        return cached_isp
    
    try:
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=2)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                isp = data.get('isp', 'Unknown')
                cache.set(cache_key, isp, 3600)
                return isp
    except Exception:
        pass
    
    return 'Unknown'


def generate_session_token():
    """Generate unique session token"""
    import secrets
    return secrets.token_urlsafe(32)


def rate_limit_check(key, limit=5, window=300):
    """
    Check rate limit for OTP verification
    """
    from django.core.cache import cache
    from datetime import timedelta
    from django.utils import timezone
    
    cache_key = f"rate_limit:{key}"
    current = cache.get(cache_key)
    
    if current is None:
        cache.set(cache_key, 1, window)
        return True, limit - 1
    
    if current >= limit:
        return False, 0
    
    cache.incr(cache_key)
    return True, limit - current - 1

         
import hashlib
from django.utils import timezone

#  Fingerprint --------------------------------------------------
def get_device_fingerprint(request):
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    accept_language = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
    ip_address = get_client_ip(request)

    fingerprint_string = f"{user_agent}|{accept_language}|{ip_address}"
    return hashlib.sha256(fingerprint_string.encode()).hexdigest()




def check__suspicious_activity(user, request, activity_type, details=None):
    ip_address = get_client_ip(request)
    location = get_location_from_ip(ip_address)
    device_info = parse_device_info(request)

    cache_key = f"suspicious_{activity_type}_{user.id}_{ip_address}"
    attempt_count = cache.get(cache_key, 0) + 1
    cache.set(cache_key, attempt_count, 300)

    severity = 1

    if attempt_count >= 10:
        severity = 4

        SecurityAlert.objects.create(
            title=f"Critical: Multiple {activity_type} attempts",
            alert_type=SecurityAlert.AlertType.BRUTE_FORCE,
            priority=SecurityAlert.Priority.URGENT,
            user=user,
            message=f"{attempt_count} attempts in 5 minutes from {ip_address}",
            ip_address=ip_address,
            location=location
        )

    elif attempt_count >=5:
        severity = 3
    elif attempt_count >=3:
        severity = 2

    activity = SuspiciousActivity.objects.create(
        user=user,
        activity_type=activity_type,
        severity=severity,
        ip_address=ip_address,
        location=location,
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        device_info=device_info,
        details=details,
        metadata={
            'attempt_count': attempt_count,
            'timestamp': str(timezone.now())
        }
        

    )

    return activity


def is_ip_blocked(ip_address):
    """
    Check if IP address is blocked
    """
    cache_key = f"blocked_ip_{ip_address}"
    return cache.get(cache_key, False)


def block_ip(ip_address, duration_minutes=60, reason=None):
    """
    Block an IP address temporarily
    """
    cache_key = f"blocked_ip_{ip_address}"
    cache.set(cache_key, {
        'reason': reason,
        'blocked_at': str(timezone.now())
    }, duration_minutes * 60)
    
    from .models import SuspiciousActivity
    SuspiciousActivity.objects.create(
        user=None,
        activity_type=SuspiciousActivity.ActivityType.ACCOUNT_FROZEN,
        severity=SuspiciousActivity.Severity.HIGH,
        ip_address=ip_address,
        details=f"IP blocked: {reason}"
    )
    
    return True



# Login metrics -------------------------------------------
def calculate_login_metrics(date=None):
    if date is None:
        date = timezone.now().date()
    
    date_start = timezone.make_aware(datetime.combine)
