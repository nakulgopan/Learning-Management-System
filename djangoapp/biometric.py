"""Fingerprint / device-unlock (WebAuthn) and access-code support.

* The Principal enrols fingerprints on the "Secret keys" page (after entering the access code).
* An enrolled Principal fingerprint can be used instead of typing the secret key on
  - the Admin / Department / Exam Cell key page, and
  - the faculty registration key page.
* The Secret keys page itself needs the Principal's access code OR their fingerprint.

WebAuthn only works on https:// or on http://localhost (not on an IP address).
"""
import json
import time
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from webauthn import (
    generate_authentication_options, generate_registration_options,
    verify_authentication_response, verify_registration_response,
)
from webauthn.helpers import base64url_to_bytes, bytes_to_base64url, options_to_json
from webauthn.helpers.structs import (
    AuthenticatorAttachment, AuthenticatorSelectionCriteria, PublicKeyCredentialDescriptor,
    ResidentKeyRequirement, UserVerificationRequirement,
)

from djangoapp.models import BiometricCredential, PrincipalAccess, faculty_login

CHALLENGE = 'bio_challenge'
UNLOCK = 'principal_keys_unlock'
UNLOCK_SECONDS = 300
MAX_FAILS = 5
LOCK_MINUTES = 5


# ----------------------------------------------------------------------------- helpers
def _rp(request):
    host = request.get_host()
    return host.split(':')[0], f"{request.scheme}://{host}"


def _is_ip(host):
    return host.replace('.', '').isdigit() or ':' in host


def principal_usernames():
    """f_username of every approved faculty member who is currently the Principal."""
    return {f.f_username for f in faculty_login.objects.filter(
        approval_status='approved', special_responsibility='Principal')}


def current_principal(request):
    username = request.session.get('f_username')
    if not username:
        return None
    user = faculty_login.objects.filter(f_username=username).first()
    if user and user.approval_status == 'approved' and getattr(user, 'special_responsibility', '') == 'Principal':
        return user
    return None


def bio_available():
    """True when at least one current Principal has a fingerprint enrolled."""
    owners = principal_usernames()
    return any(c.owner in owners for c in BiometricCredential.objects.all())


def is_unlocked(request, user):
    data = request.session.get(UNLOCK) or {}
    return bool(user) and data.get('u') == user.f_username and time.time() - data.get('t', 0) < UNLOCK_SECONDS


def can_enrol(request, user):
    """Unlocked with the code/fingerprint, or no access code has been created yet."""
    return bool(user) and (is_unlocked(request, user)
                           or not PrincipalAccess.objects.filter(owner=user.f_username).exists())


def _unlock(request, user):
    request.session[UNLOCK] = {'u': user.f_username, 't': time.time()}


def _json_error(message, status=400):
    return JsonResponse({'ok': False, 'error': message}, status=status)


def _body(request):
    try:
        return json.loads(request.body or b'{}')
    except ValueError:
        return {}


# ----------------------------------------------------------------------------- enrol a fingerprint
@require_POST
def bio_register_options(request):
    user = current_principal(request)
    if not user or not can_enrol(request, user):
        return _json_error('Unlock the secret keys page first.', 403)
    rp_id, _ = _rp(request)
    if _is_ip(rp_id):
        return _json_error('Open the site as http://localhost:8000 (not an IP address) to use a fingerprint.')
    existing = [PublicKeyCredentialDescriptor(id=base64url_to_bytes(c.credential_id))
                for c in BiometricCredential.objects.filter(owner=user.f_username)]
    options = generate_registration_options(
        rp_id=rp_id, rp_name='GEC Kaadoor',
        user_id=str(user.pk).encode(), user_name=user.f_email or user.f_username,
        user_display_name=f"{user.f_fname} {user.f_lname}".strip() or user.f_username,
        authenticator_selection=AuthenticatorSelectionCriteria(
            # No attachment restriction: this laptop (Windows Hello), a phone (QR code) or a USB key all work.
            resident_key=ResidentKeyRequirement.DISCOURAGED,
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
        exclude_credentials=existing,
    )
    request.session[CHALLENGE] = bytes_to_base64url(options.challenge)
    return JsonResponse({'ok': True, 'options': json.loads(options_to_json(options))})


@require_POST
def bio_register_verify(request):
    user = current_principal(request)
    if not user or not can_enrol(request, user):
        return _json_error('Unlock the secret keys page first.', 403)
    challenge = request.session.pop(CHALLENGE, None)
    if not challenge:
        return _json_error('The request expired. Try again.')
    rp_id, origin = _rp(request)
    data = _body(request)
    try:
        verified = verify_registration_response(
            credential=data.get('credential'), expected_challenge=base64url_to_bytes(challenge),
            expected_rp_id=rp_id, expected_origin=origin, require_user_verification=True,
        )
    except Exception as exc:  # noqa: BLE001
        return _json_error(f'Fingerprint could not be verified: {exc}')
    BiometricCredential.objects.create(
        owner=user.f_username,
        credential_id=bytes_to_base64url(verified.credential_id),
        public_key=bytes_to_base64url(verified.credential_public_key),
        sign_count=verified.sign_count,
        label=(data.get('label') or 'Fingerprint').strip()[:80],
    )
    _unlock(request, user)
    return JsonResponse({'ok': True})


# ----------------------------------------------------------------------------- use a fingerprint
PURPOSES = ('login_key', 'faculty_reg', 'principal_keys')


def _candidates(request, purpose):
    """Credentials allowed for this purpose."""
    if purpose == 'principal_keys':
        user = current_principal(request)
        return list(BiometricCredential.objects.filter(owner=user.f_username)) if user else []
    owners = principal_usernames()
    return [c for c in BiometricCredential.objects.all() if c.owner in owners]


@require_POST
def bio_auth_options(request):
    purpose = _body(request).get('purpose')
    if purpose not in PURPOSES:
        return _json_error('Unknown request.')
    rp_id, _ = _rp(request)
    if _is_ip(rp_id):
        return _json_error('Open the site as http://localhost:8000 (not an IP address) to use a fingerprint.')
    creds = _candidates(request, purpose)
    if not creds:
        return _json_error('No fingerprint has been enrolled yet.')
    options = generate_authentication_options(
        rp_id=rp_id,
        allow_credentials=[PublicKeyCredentialDescriptor(id=base64url_to_bytes(c.credential_id)) for c in creds],
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    request.session[CHALLENGE] = bytes_to_base64url(options.challenge)
    return JsonResponse({'ok': True, 'options': json.loads(options_to_json(options))})


@require_POST
def bio_auth_verify(request):
    from djangoapp.portal_views import KEY_FLAG, _safe_next
    data = _body(request)
    purpose = data.get('purpose')
    credential = data.get('credential') or {}
    challenge = request.session.pop(CHALLENGE, None)
    if purpose not in PURPOSES or not challenge:
        return _json_error('The request expired. Try again.')
    cred = next((c for c in _candidates(request, purpose) if c.credential_id == credential.get('id')), None)
    if cred is None:
        return _json_error('This fingerprint is not allowed here.', 403)
    rp_id, origin = _rp(request)
    try:
        verified = verify_authentication_response(
            credential=credential, expected_challenge=base64url_to_bytes(challenge),
            expected_rp_id=rp_id, expected_origin=origin,
            credential_public_key=base64url_to_bytes(cred.public_key),
            credential_current_sign_count=cred.sign_count, require_user_verification=True,
        )
    except Exception as exc:  # noqa: BLE001
        return _json_error(f'Fingerprint was not recognised: {exc}', 403)
    cred.sign_count = verified.new_sign_count
    cred.save()
    if purpose == 'login_key':
        request.session[KEY_FLAG] = True
        return JsonResponse({'ok': True, 'redirect': _safe_next(data.get('next'))})
    if purpose == 'faculty_reg':
        request.session['faculty_reg_ok'] = True
        return JsonResponse({'ok': True, 'redirect': reverse('Faculty')})
    user = current_principal(request)
    _unlock(request, user)
    return JsonResponse({'ok': True, 'redirect': '/faculty/secret-keys/'})


# ----------------------------------------------------------------------------- Principal's secret keys page
def principal_secret_keys(request):
    """Only the Principal, after entering their access code or using their fingerprint."""
    from djangoapp.models import LoginSecret, SuperAdminConfig
    from djangoapp.portal_views import _generate_key
    user = current_principal(request)
    if user is None:
        if request.session.get('f_username'):
            messages.error(request, 'Only the Principal can open the secret keys.')
            return redirect('facultydashboard')
        return redirect('faclogin')

    access = PrincipalAccess.objects.filter(owner=user.f_username).first()
    unlocked = is_unlocked(request, user)

    if request.method == 'POST':
        action = request.POST.get('action')
        pin = (request.POST.get('pin') or '').strip()

        if action == 'set_pin':  # first time, or change while unlocked
            if access and not unlocked:
                messages.error(request, 'Enter the current access code first.')
            elif not (pin.isdigit() and 4 <= len(pin) <= 8):
                messages.error(request, 'The access code must be 4 to 8 digits.')
            elif pin != (request.POST.get('pin2') or '').strip():
                messages.error(request, 'The two codes do not match.')
            else:
                if access:
                    access.pin_hash = make_password(pin)
                    access.failed = 0
                    access.save()
                else:
                    PrincipalAccess.objects.create(owner=user.f_username, pin_hash=make_password(pin))
                _unlock(request, user)
                messages.success(request, 'Access code saved.')

        elif action == 'unlock' and access:
            now = timezone.now()
            if access.locked_until and access.locked_until > now:
                messages.error(request, 'Too many wrong codes. Try again in a few minutes.')
            elif check_password(pin, access.pin_hash):
                access.failed = 0
                access.locked_until = None
                access.save()
                _unlock(request, user)
            else:
                access.failed += 1
                if access.failed >= MAX_FAILS:
                    access.failed = 0
                    access.locked_until = now + timedelta(minutes=LOCK_MINUTES)
                    messages.error(request, f'Too many wrong codes. Locked for {LOCK_MINUTES} minutes.')
                else:
                    messages.error(request, 'Wrong access code.')
                access.save()

        elif action == 'lock':
            request.session.pop(UNLOCK, None)

        elif not unlocked:
            messages.error(request, 'Unlock with your access code or fingerprint first.')

        elif action == 'regenerate_login':
            LoginSecret.get_solo().set_key(_generate_key())
            messages.success(request, 'A new login secret key was generated.')
        elif action == 'regenerate_superadmin':
            cfg = SuperAdminConfig.get_solo()
            cfg.secret_key = _generate_key(20)
            cfg.save()
            messages.success(request, 'A new superadmin secret key was generated.')
        elif action == 'remove_bio':
            BiometricCredential.objects.filter(pk=request.POST.get('cred_id'), owner=user.f_username).delete()
            messages.success(request, 'Fingerprint removed.')
        return redirect('principal_secret_keys')

    host = request.get_host()
    ctx = {
        'host_is_ip': _is_ip(host.split(':')[0]),
        'port': host.split(':')[1] if ':' in host else '8000',
        'has_pin': bool(access),
        'unlocked': unlocked,
        'has_bio': BiometricCredential.objects.filter(owner=user.f_username).exists(),
        'credentials': BiometricCredential.objects.filter(owner=user.f_username) if unlocked else [],
        'locked_until': access.locked_until if access and access.locked_until and access.locked_until > timezone.now() else None,
    }
    if unlocked:
        ctx['login_key'] = LoginSecret.get_solo().reveal()
        cfg = SuperAdminConfig.get_solo()
        ctx['superadmin_key'] = cfg.secret_key
        ctx['superadmin_username'] = cfg.username
        ctx['superadmin_password'] = cfg.password
        ctx['admin_username'] = getattr(settings, 'COLLEGE_ADMIN_USERNAME', 'admin')
        ctx['admin_password'] = getattr(settings, 'COLLEGE_ADMIN_PASSWORD', 'admin123')
    return render(request, 'principal_secret_keys.html', ctx)

