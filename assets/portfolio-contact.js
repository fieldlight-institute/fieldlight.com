const button = document.querySelector('#copy-email');
const status = document.querySelector('#copy-status');
if (button && status && navigator.clipboard && window.isSecureContext) {
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText('anni@fieldlight.com');
      status.textContent = 'Email address copied.';
    } catch {
      status.textContent = 'Please select and copy the email address above.';
    }
  });
}
