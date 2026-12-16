/* Fingerprint / device unlock (WebAuthn) helpers.
 * [data-bio-auth="login_key|faculty_reg|principal_keys"]  -> sign in with a fingerprint
 * [data-bio-register]                                      -> enrol a fingerprint
 */
(function () {
  function toBuf(b64url) {
    var s = b64url.replace(/-/g, '+').replace(/_/g, '/');
    while (s.length % 4) s += '=';
    var bin = atob(s), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out.buffer;
  }
  function toB64url(buf) {
    var bytes = new Uint8Array(buf), s = '';
    for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function csrf() {
    var el = document.querySelector('input[name=csrfmiddlewaretoken]');
    return el ? el.value : '';
  }
  function post(url, data) {
    return fetch(url, {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() },
      body: JSON.stringify(data || {})
    }).then(function (r) { return r.json(); });
  }
  function say(btn, text, bad) {
    var box = document.querySelector('[data-bio-status]');
    if (!box) return;
    box.textContent = text;
    box.style.color = bad ? '#b3261e' : '#17593b';
    box.style.display = text ? 'block' : 'none';
  }
  function friendly(e) {
    var n = e && e.name;
    if (n === 'NotAllowedError') return 'Cancelled or timed out. If no fingerprint prompt appeared, set up Windows Hello (Settings > Accounts > Sign-in options) or choose "Use a phone" in the browser prompt, then try again.';
    if (n === 'InvalidStateError') return 'This fingerprint / device is already added.';
    if (n === 'SecurityError') return 'Open the site as http://localhost:8000 (not 127.0.0.1) and try again.';
    if (n === 'NotSupportedError') return 'This device cannot do fingerprint login. Try a phone or a USB security key.';
    return (e && e.message) || 'Fingerprint was cancelled.';
  }
  function supported() {
    return window.PublicKeyCredential && navigator.credentials && navigator.credentials.create;
  }

  function authenticate(btn) {
    var purpose = btn.getAttribute('data-bio-auth');
    var next = btn.getAttribute('data-next') || '';
    if (!supported()) { say(btn, 'This browser does not support fingerprint login.', true); return; }
    say(btn, 'Preparing...');
    post('/biometric/auth/options/', { purpose: purpose }).then(function (res) {
      if (!res.ok) throw new Error(res.error);
      var o = res.options;
      o.challenge = toBuf(o.challenge);
      (o.allowCredentials || []).forEach(function (c) { c.id = toBuf(c.id); });
      say(btn, 'Touch the fingerprint sensor / use your device unlock...');
      return navigator.credentials.get({ publicKey: o });
    }).then(function (cred) {
      return post('/biometric/auth/verify/', {
        purpose: purpose, next: next,
        credential: {
          id: cred.id, rawId: toB64url(cred.rawId), type: cred.type,
          response: {
            clientDataJSON: toB64url(cred.response.clientDataJSON),
            authenticatorData: toB64url(cred.response.authenticatorData),
            signature: toB64url(cred.response.signature),
            userHandle: cred.response.userHandle ? toB64url(cred.response.userHandle) : null
          },
          clientExtensionResults: cred.getClientExtensionResults ? cred.getClientExtensionResults() : {}
        }
      });
    }).then(function (res) {
      if (!res.ok) throw new Error(res.error);
      window.location.href = res.redirect;
    }).catch(function (e) { say(btn, friendly(e), true); });
  }

  function register(btn) {
    if (!supported()) { say(btn, 'This browser does not support fingerprint login.', true); return; }
    var labelEl = document.querySelector('[data-bio-label]');
    say(btn, 'Preparing...');
    post('/biometric/register/options/', {}).then(function (res) {
      if (!res.ok) throw new Error(res.error);
      var o = res.options;
      o.challenge = toBuf(o.challenge);
      o.user.id = toBuf(o.user.id);
      (o.excludeCredentials || []).forEach(function (c) { c.id = toBuf(c.id); });
      say(btn, 'Touch the fingerprint sensor / use your device unlock...');
      return navigator.credentials.create({ publicKey: o });
    }).then(function (cred) {
      return post('/biometric/register/verify/', {
        label: labelEl ? labelEl.value : '',
        credential: {
          id: cred.id, rawId: toB64url(cred.rawId), type: cred.type,
          response: {
            clientDataJSON: toB64url(cred.response.clientDataJSON),
            attestationObject: toB64url(cred.response.attestationObject),
            transports: cred.response.getTransports ? cred.response.getTransports() : []
          },
          clientExtensionResults: cred.getClientExtensionResults ? cred.getClientExtensionResults() : {}
        }
      });
    }).then(function (res) {
      if (!res.ok) throw new Error(res.error);
      window.location.reload();
    }).catch(function (e) { say(btn, friendly(e), true); });
  }

  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-bio-auth]');
    if (a) { ev.preventDefault(); authenticate(a); return; }
    var r = ev.target.closest('[data-bio-register]');
    if (r) { ev.preventDefault(); register(r); }
  });
})();

